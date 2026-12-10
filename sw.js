// Watchtower Conductor offline helper. Online: always gets the newest page and weeks.
// Offline (or very slow wifi): opens the copy saved on this iPad.
const CACHE = 'mw-4e8d57ceae';
const CORE = ['./', './index.html', './manifest.webmanifest', './icon-180.png', './icon-512.png', './weeks/index.json'];
const PICS = ["./pics/2026-11-23-0.jpg", "./pics/2026-11-23-1.jpg", "./pics/2026-11-23-10.jpg", "./pics/2026-11-23-13.jpg", "./pics/2026-11-23-14.jpg", "./pics/2026-11-23-7.jpg", "./pics/2026-11-23-8.jpg", "./pics/2026-11-23-9.jpg", "./pics/2026-11-30-18.jpg", "./pics/2026-11-30-19.jpg", "./pics/2026-11-30-2.jpg", "./pics/2026-11-30-20.jpg", "./pics/2026-11-30-21.jpg", "./pics/2026-11-30-22.jpg", "./pics/2026-11-30-3.jpg", "./pics/2026-12-07-0.jpg", "./pics/2026-12-07-4.jpg", "./pics/2026-12-07-5.jpg", "./pics/2026-12-07-6.jpg", "./pics/2026-12-07-7.jpg", "./pics/2026-12-07-8.jpg", "./pics/2026-12-14-0.jpg", "./pics/2026-12-14-1.jpg", "./pics/2026-12-14-10.jpg", "./pics/2026-12-14-11.jpg", "./pics/2026-12-14-2.jpg", "./pics/2026-12-14-6.jpg", "./pics/2026-12-14-7.jpg", "./pics/2026-12-14-8.jpg", "./pics/2026-12-14-9.jpg", "./pics/2026-12-21-0.jpg", "./pics/2026-12-21-1.jpg", "./pics/2026-12-21-10.jpg", "./pics/2026-12-21-5.jpg", "./pics/2026-12-21-6.jpg", "./pics/2026-12-21-7.jpg", "./pics/2026-12-21-8.jpg", "./pics/2026-12-21-9.jpg", "./pics/2026-12-28-0.jpg", "./pics/2026-12-28-1.jpg", "./pics/2026-12-28-10.jpg", "./pics/2026-12-28-5.jpg", "./pics/2026-12-28-6.jpg", "./pics/2026-12-28-7.jpg", "./pics/2026-12-28-8.jpg", "./pics/2026-12-28-9.jpg"]; // every workbook picture, saved for offline use
self.addEventListener('install', e => {
  e.waitUntil(caches.open(CACHE).then(c => c.addAll(CORE).then(() => Promise.all(PICS.map(u => c.add(u).catch(() => {}))))).then(() => self.skipWaiting()));
});
self.addEventListener('activate', e => {
  e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => k.startsWith('mw-') && k !== CACHE).map(k => caches.delete(k)))).then(() => self.clients.claim()));
});
function networkFirst(req, key) {
  return new Promise(resolve => {
    let done = false;
    const fallback = () => caches.match(key || req, {ignoreSearch: true}).then(r => r || caches.match('./index.html'));
    const timer = setTimeout(() => { fallback().then(r => { if (r && !done) { done = true; resolve(r); } }); }, 3500);
    fetch(req, {cache: 'no-store'}).then(res => {
      if (res && res.ok) { const copy = res.clone(); caches.open(CACHE).then(c => c.put(key || req, copy)); }
      if (!done) { done = true; clearTimeout(timer); resolve(res); }
    }).catch(() => { clearTimeout(timer); fallback().then(r => { if (!done) { done = true; resolve(r || Response.error()); } }); });
  });
}
self.addEventListener('fetch', e => {
  const req = e.request;
  if (req.method !== 'GET') return;
  const url = new URL(req.url);
  if (req.mode === 'navigate') { e.respondWith(networkFirst(req, './index.html')); return; }
  if (url.origin === location.origin && url.pathname.endsWith('.json')) { e.respondWith(networkFirst(req, url.pathname)); return; }
  // fonts, icons, pictures: use the saved copy, fetch and save it the first time
  e.respondWith(caches.match(req).then(hit => hit || fetch(req).then(res => {
    if (res && (res.ok || res.type === 'opaque')) { const copy = res.clone(); caches.open(CACHE).then(c => c.put(req, copy)); }
    return res;
  }).catch(() => Response.error())));
});
