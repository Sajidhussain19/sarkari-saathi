// Sarkari Saathi service worker: makes the app installable and opens the app shell offline.
// API calls always go to the network (never cached), so no personal data is stored here.
const CACHE = 'saathi-shell-v1'
const SHELL = ['/', '/manifest.webmanifest', '/icon-192.png', '/icon-512.png', '/icon.svg']

self.addEventListener('install', (e) => {
  e.waitUntil(caches.open(CACHE).then((c) => c.addAll(SHELL)).then(() => self.skipWaiting()))
})
self.addEventListener('activate', (e) => {
  e.waitUntil(caches.keys().then((ks) => Promise.all(ks.filter((k) => k !== CACHE).map((k) => caches.delete(k)))).then(() => self.clients.claim()))
})
self.addEventListener('fetch', (e) => {
  const url = new URL(e.request.url)
  if (e.request.method !== 'GET' || url.origin !== self.location.origin || url.pathname.startsWith('/api/')) return
  // Network first (always fresh during the demo), cache as fallback for offline opening.
  e.respondWith(
    fetch(e.request)
      .then((res) => {
        if (res.ok && (e.request.mode === 'navigate' || url.pathname.startsWith('/assets/'))) {
          const copy = res.clone()
          caches.open(CACHE).then((c) => c.put(e.request.mode === 'navigate' ? '/' : e.request, copy))
        }
        return res
      })
      .catch(() => caches.match(e.request.mode === 'navigate' ? '/' : e.request))
  )
})
