"""Nimmt alle Sätze der Trainer auf, jeder Trainer mit eigener Stimme, und hört jede Aufnahme automatisch gegen.
python tools/build_stimmen.py saetze.txt ZIEL TEIL TEILE s|e|rufe [trainer …]
saetze.txt kommt aus tools/voice_texts.tscn. Ergebnis: ZIEL/<trainer>/<kennung>.mp3, Prüfwerte in ZIEL/pruefung_<teil>.txt
„rufe“ nimmt die kurzen Ausrufe aus data/voice.txt und scripts/bots.gd auf (ZIEL/rufe/<trainer>/*.ogg, danach nach assets/voice/ kopieren).
Braucht: pip install supertonic onnx-asr num2words, ffmpeg. Stimmen: Supertonic 3 (Supertone, OpenRAIL-M)."""
import sys, os, re, copy, difflib, subprocess, numpy as np, onnxruntime as ort, onnx_asr
from num2words import num2words
from supertonic import TTS
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# Stimme A, Stimme B, Anteil B, Tempo
CAST = {'jonas': ('M1', 'M5', .5, 1.03), 'mia': ('F2', 'F2', 0, 1.02), 'emre': ('M4', 'M4', 0, 1.07), 'ben': ('M1', 'M1', 0, 1.09),
        'olga': ('F1', 'F5', .5, .95), 'lotte': ('F1', 'F1', 0, 1.0), 'amira': ('F3', 'F3', 0, .99), 'viktor': ('M1', 'M2', .5, 1.05),
        'carla': ('F4', 'F4', 0, 1.06), 'kofi': ('M2', 'M2', 0, .96), 'ingrid': ('F3', 'F5', .5, .96), 'raj': ('M3', 'M4', .3, 1.03),
        'natascha': ('F5', 'F5', 0, .99), 'maximilian': ('M5', 'M5', 0, .94)}
Z = ['', 'eins', 'zwei', 'drei', 'vier', 'fünf', 'sechs', 'sieben', 'acht']
_b = lambda c: 'Ah' if c in 'aA' else c.upper()

def sprech(t):
    """Schreibweise, die die Stimme richtig ausspricht: „Springer schlägt f 3“ -> „Springer schlägt F drei“"""
    t = re.sub(r'([a-h] ?[1-8])/(?=[a-h] ?[1-8])', r'\1 und ', t).replace(' – ', ', ').replace('–', ', ').replace('+', ' plus ').replace('%', ' Prozent').replace('/', ' ')
    if re.fullmatch(r'[a-hA-H] [1-8][.:!?]?', t): t = 'Bauer ' + t
    t = re.sub(r'\b([a-hA-H]) schlägt (?=[a-h] [1-8])', lambda m: 'Bauer ' + _b(m[1]) + ' schlägt ', t)
    t = re.sub(r'\b([a-hA-H]) ?([1-8])\b(?!\d)', lambda m: _b(m[1]) + ' ' + Z[int(m[2])], t)
    t = re.sub(r'\b([a-h])(?=-(Linie|Bauer|Läufer|Springer|Turm|Linien))', lambda m: _b(m[1]), t)
    t = re.sub(r'\b(Springer|Turm|Läufer|Dame) ([a-h]) (?=[A-H]h? )', lambda m: f'{m[1]} {_b(m[2])} ', t)
    t = re.sub(r'\b(\d+)\. (?=Zug|Reihe)', lambda m: num2words(int(m[1]), lang='de', to='ordinal') + 'n ', t)
    t = re.sub(r'\d+', lambda m: num2words(int(m[0]), lang='de'), t)
    return re.sub(r'\s+', ' ', t).strip()

# Lautschrift für Namen und Fremdwörter
LAUT = [('Najdorf', 'Naidorf'), ('Karmin-Cup', 'Karmin-Kapp'), (r'\bCup', 'Kapp'), ('Caro-Kann', 'Karo-Kann'), ('Nimzoindisch', 'Nimzo-Indisch'), ('Bogoindisch', 'Bogo-Indisch'),
        ('Réti', 'Reti'), ('Pirc', 'Pirz'), ('Byrne', 'Börn'), ('Blackmar', 'Bläckmar'), ('Grand Prix', 'Grong Prie'), ('Grand-Prix', 'Grong-Prie'), ('Isouard', 'Isuar'), ('Maróczy', 'Marozi'),
        ('Morphy', 'Morfi'), ('Smith', 'Smiss'), ('Evans', 'Ewens'), ('New York', 'Nju Jork'), ('Jobava', 'Dschobawa'), ('Attack', 'Ättäck'), (r'\bShort', 'Schort'), (r'\bMatch', 'Mätsch'), (r'\bWow', 'Wau'),
        ('Fianchetto', 'Fianketto'), ('fianchett', 'fiankett'), (r'\bColle', 'Kolle'), ('Vierspringer', 'Vier-Springer'), ('endspiel', '-Endspiel'), ('Aljechin', 'Alljechin'), (' & ', ' und '),
        # mit einem Laut-Erkenner ausgemessen: diese Schreibweisen klingen bei allen Stimmen richtiger als das Original
        ('yramid', 'üramid'), ('Karmin', 'Karrmien'), ('Revanche', 'Rehwansche'), (r'\b[Cc]hance', 'Schangse'), (r'\bC-', 'Zeh-'), (r'\bF-', 'Eff-'), (r'\bAh-', 'A-'), ('PGN', 'Peh Geh Enn'), ('FEN', 'Fenn'),
        ('Repertoirezug', 'Repertoarzug'), ('Repertoire', 'Reperto-ahr'), ('Pointe', 'Po-engte'), ('Taimanow', 'Taimanoff'), ('Panow', 'Panoff'), ('Kasparow', 'Kaspahroff'), ('Trompowsky', 'Trommpoffski'),
        ('Botwinnik', 'Bott-Winnick'), ('Tartakower', 'Tartakohwer'), ('Winawer', 'Winahwer'), ('Scheveninger', 'Schehweninger'), ('Marshall', 'Marschal'), (r'\bBird', 'Bört'), ('Engine', 'Ändschin'),
        ('ymmetri', 'ümetri'), ('ystem', 'üstem'), ('irgendwann', 'irgend-wann'), ('hierher', 'hier-her'), ('Igel-Stil', 'Igel-Stiel'), ('Zentrumshebel', 'Zentrums-Hebel'), ('odern', 'odärn'), ('enial', 'enjahl')]
def laut(t):
    for a, b in LAUT: t = re.sub(a, b, t)
    t = re.sub(r'([A-H]h? (?:eins|zwei|drei|vier|fünf|sechs|sieben|acht))-(?=[A-H])', r'\1, ', t)
    return re.sub(r'\b(schlägt|[Nn]immt) G (?=zwei|drei|vier|fünf|sechs|sieben|acht|eins)', r'\1 Geh ', t)   # „schlägt G“ verhaspelt sich

def dauer(t):
    """Erwartete Dauer in Sekunden bei Tempo 1: Verhaspler fallen durch Überlänge auf"""
    n = len(re.findall(r'[aeiouyäöü]+', t.lower())) + .9 * len(re.findall(r'\b[A-H]\b', t))
    return .28 + .19 * n + .28 * len(re.findall(r'[,;:.!?]\s', t))

def norm(t):
    t = sprech(t).lower().replace('ß', 'ss')
    for i, w in enumerate(Z):
        if w: t = re.sub(r'\b%s\b' % w, str(i), t)
    t = re.sub(r'\bah\b', 'a', re.sub(r'[^\wäöü ]', ' ', t))
    return re.sub(r'\s+', '', t)

if __name__ == '__main__':
    src, ziel, part, parts, what = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), sys.argv[5]
    who = sys.argv[6:] or list(CAST)
    so = ort.SessionOptions(); so.intra_op_num_threads = 1; so.inter_op_num_threads = 1
    asr = onnx_asr.load_model('nemo-parakeet-tdt-0.6b-v3', quantization='int8', sess_options=so)
    tts = TTS(auto_download=False, intra_op_num_threads=1, inter_op_num_threads=1); R = tts.sample_rate
    def style(a, b, w):
        s = copy.deepcopy(tts.get_voice_style(voice_name=a)); o = tts.get_voice_style(voice_name=b)
        for k, x in vars(s).items():
            if isinstance(x, np.ndarray) and x.dtype.kind == 'f': setattr(s, k, (x * (1 - w) + getattr(o, k) * w).astype(x.dtype))
        return s
    def syn(t, s, v):
        a = np.asarray(tts.synthesize(t, voice_style=s, lang='de', total_steps=8, speed=v)[0], 'f4').squeeze()
        e = np.where(np.abs(a) > .012)[0]
        return a[max(0, e[0] - int(.02 * R)):e[-1] + int(.05 * R)] if len(e) else a
    to16 = lambda a: np.interp(np.arange(0, len(a), R / 16000), np.arange(len(a)), a).astype('f4')
    if what == 'rufe':
        tone = dict(re.findall(r'(\w+) = "(warm|frech|streng)"', open(ROOT + '/scripts/voice.gd').read())); text = {}; bots = {}
        for l in open(ROOT + '/data/voice.txt'):
            p = l.strip().split('|')
            if len(p) == 3: text.setdefault(p[0], {}).setdefault(p[1], []).append(p[2])
        for l in open(ROOT + '/scripts/bots.gd'):
            m = re.match(r'\s*\{id = "(\w+)"', l)
            if m: bots[m[1]] = {k: re.search(r'\b%s = "([^"]*)"' % k, l)[1] for k in ('hi', 'win', 'lose')}
        jobs = lambda w: [(f'{ziel}/rufe/{w}/{k}_0.ogg', t) for k, t in bots[w].items()] + [(f'{ziel}/rufe/{w}/{k}_{i}.ogg', t) for k, a in text[tone[w]].items() for i, t in enumerate(a)]
    else:
        L = [l.rstrip('\n').split('|', 2) for l in open(src, encoding='utf8')]
        jobs = lambda w: [(f'{ziel}/{w}/{k}.mp3', t) for k, s, t in L if s == what]
    os.makedirs(ziel, exist_ok=True); log = open(f'{ziel}/pruefung_{part}.txt', 'a')
    for w in who:
        a, b, m, v = CAST[w]; s = style(a, b, m)
        pre = np.r_[to16(syn('Guten Tag, wir spielen heute zusammen eine Partie Schach.', s, v)), np.zeros(6400, 'f4')]
        def sag(t):
            say = laut(sprech(t.replace('…', '').strip()))
            return say[:-1] + '.' if say.endswith(':') and len(say) < 26 else say
        def save(f, t, x, q, n, h):
            rms = np.sqrt((x[np.abs(x) > .01] ** 2).mean()); x = np.clip(x * min(.15 / rms, .95 / np.abs(x).max()), -1, 1)
            x = np.r_[x, np.zeros(int(R * (.06 if t.endswith(':') else .2)), 'f4')]
            enc = ['-c:a', 'libvorbis', '-q:a', '1'] if f.endswith('.ogg') else ['-c:a', 'libmp3lame', '-b:a', '32k', '-write_xing', '0', '-id3v2_version', '0']
            tmp = f[:-4] + '.tmp' + f[-4:]
            subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'f32le', '-ar', str(R), '-ac', '1', '-i', '-', '-ar', '24000', *enc, tmp], input=x.astype('f4').tobytes(), check=True)
            os.replace(tmp, f)
            log.write(f'{w}|{os.path.basename(f)}|{q:.2f}|{n}|{len(x) / R:.1f}|{t}|{h}\n'); log.flush()
        # NUR=liste: „trainer|kennung“ je Zeile gezielt neu aufnehmen, mit mehreren Schreibweisen
        nur = set(open(os.environ['NUR'], encoding='utf8').read().split()) if 'NUR' in os.environ else None
        J = [x for x in jobs(w) if w + '|' + os.path.basename(x[0])[:-4] in nur][part::parts] if nur else [x for x in jobs(w)[part::parts] if not os.path.exists(x[0])]
        def gut(t, x):
            o = asr.recognize(np.r_[pre, to16(x), np.zeros(3200, 'f4')], sample_rate=16000)
            o = re.sub(r'^.*?(partie|party) ?sch\w*\W*', '', o, count=1, flags=re.I | re.S)
            q = max(difflib.SequenceMatcher(None, norm(z), norm(o), autojunk=False).ratio() for z in (t, laut(sprech(t))))
            e = dauer(sag(t)) / v
            return q, q - max(0, len(x) / R / e - 1.3) - max(0, .6 - len(x) / R / e), o
        if J: os.makedirs(os.path.dirname(J[0][0]), exist_ok=True)
        while J:
            if nur:
                f, t = J.pop(0); best = None; say = sag(t)
                V = [say, say, re.sub(r'\bG (?=[a-zü]{3,6}\b)', 'Geh ', say), re.sub(r'\b(Dame|Turm|Springer|Läufer|König) (?=[A-H]h? )', r'\1, ', say), re.sub(r'\bH (?=[a-zü]{3,6}\b)', 'Hah ', say), say, say]
                for k, y in enumerate(V):
                    x = syn(y, s, v * (1, .97, 1, 1, 1, .92, 1.04)[k]); q, g, o = gut(t, x)
                    if best is None or g > best[0]: best = (g, x, k + 1, o, q)
                    if g >= .97: break
                save(f, t, best[1], best[0], best[2], best[3]); continue
            G, sec = [], 0
            while J and len(G) < 10 and sec < 22:   # mehrere Sätze sprechen und zusammen gegenhören
                f, t = J.pop(0); x = syn(sag(t), s, v); G.append([f, t, x]); sec += len(x) / R + .5
            h = norm(asr.recognize(np.concatenate([pre[:0]] + [np.r_[to16(x), np.zeros(8000, 'f4')] for _, _, x in G]), sample_rate=16000))
            want = ''.join(norm(t) for _, t, _ in G); hit = np.zeros(len(want) + 1); extra = np.zeros(len(want) + 1)
            for op, a1, a2, b1, b2 in difflib.SequenceMatcher(None, want, h, autojunk=False).get_opcodes():
                if op == 'equal': hit[a1:a2] = 1
                else: extra[min(a1, len(want) - 1)] += max(0, (b2 - b1) - (a2 - a1))
            at = 0
            for f, t, x in G:
                n = len(norm(t)); q = (hit[at:at + n].sum() - extra[at:at + n].sum()) / max(1, n); at += n
                ok = .93 if n > 12 else .99
                if q >= ok and len(x) / R < 1.45 * dauer(sag(t)) / v: save(f, t, x, q, 1, ''); continue
                best = None
                for k in range(4):   # auffällig: einzeln prüfen und notfalls neu sprechen
                    if k: x = syn(sag(t), s, v * (1, 1, .94, .9)[k])
                    o = re.sub(r'^.*?schach\W*', '', asr.recognize(np.r_[pre, to16(x), np.zeros(3200, 'f4')], sample_rate=16000), count=1, flags=re.I | re.S)
                    q = difflib.SequenceMatcher(None, norm(t), norm(o), autojunk=False).ratio()
                    if best is None or q > best[0]: best = (q, x, k + 1, o)
                    if q >= ok: break
                save(f, t, best[1], best[0], best[2], best[3])
        print('FERTIG', w, what, part, flush=True)
