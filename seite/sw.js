// Offline-Betrieb: Alle Dateien einer Fassung werden zusammen gespeichert. VERSION setzt tools/build.sh.
const VERSION = 'karmin-8659c71634cf';
const FILES = ['./', 'index.html', 'index.js', 'daten.bin', 'engine.bin', 'index.audio.worklet.js', 'index.audio.position.worklet.js', 'stockfish.js', 'stockfish.wasm', 'index.apple-touch-icon.png', 'index.icon.png', 'manifest.webmanifest', 'icon-192.png', 'icon-512.png', 'fb/app.js', 'fb/auth.js'];
self.addEventListener('install', e => e.waitUntil(caches.open(VERSION).then(c => c.addAll(FILES.map(f => new Request(f, { cache: 'reload' }))))));
self.addEventListener('activate', e => e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => (k.startsWith('karmin-') && k !== VERSION) || (k.startsWith('stimmen-') && k !== 'stimmen-3')).map(k => caches.delete(k)))).then(() => self.clients.claim())));
self.addEventListener('message', e => { if (e.data === 'neu') self.skipWaiting(); });
self.addEventListener('fetch', e => {
  if (e.request.method !== 'GET' || new URL(e.request.url).origin !== location.origin) return;
  if (/\/(stimmen|klang)\//.test(e.request.url)) {   // Trainerstimmen und Musik: einmal gehört, danach offline da
    e.respondWith(caches.open('stimmen-3').then(c => c.match(e.request).then(r => r || fetch(e.request).then(n => { if (n.ok) c.put(e.request, n.clone()); return n; }))));
    return;
  }
  e.respondWith(caches.open(VERSION).then(c => c.match(e.request, { ignoreSearch: true })).then(r => r || fetch(e.request)));
});
