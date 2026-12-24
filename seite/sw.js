// Offline-Betrieb: Alle Dateien einer Fassung werden zusammen gespeichert. VERSION setzt tools/build.sh.
const VERSION = 'karmin-00df1f6bcdf1';
const FILES = ['./', 'index.html', 'index.js', 'index.pck', 'engine.bin', 'index.audio.worklet.js', 'index.audio.position.worklet.js', 'stockfish.js', 'stockfish.wasm', 'index.apple-touch-icon.png', 'index.icon.png', 'manifest.webmanifest', 'icon-192.png', 'icon-512.png'];
self.addEventListener('install', e => e.waitUntil(caches.open(VERSION).then(c => c.addAll(FILES.map(f => new Request(f, { cache: 'reload' }))))));
self.addEventListener('activate', e => e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => k.startsWith('karmin-') && k !== VERSION).map(k => caches.delete(k)))).then(() => self.clients.claim())));
self.addEventListener('fetch', e => {
  if (e.request.method !== 'GET' || new URL(e.request.url).origin !== location.origin) return;
  e.respondWith(caches.open(VERSION).then(c => c.match(e.request, { ignoreSearch: true })).then(r => r || fetch(e.request)));
});
