/* Pique © 2026 Alpique · PQ-DD818F-FC8EF9. Todos los derechos reservados. */
// Pique: guarda la app para usarla sin señal. El pronóstico se guarda aparte, en la propia app.
const VERSION = 'pique-v183';
const BASE = ['./', 'index.html', 'manifest.webmanifest', 'icons/pique-48.png', 'icons/pique-180.png', 'icons/pique-192.png', 'icons/pique-512.png', 'icons/pique-maskable-512.png', 'icons/qr-instalar.png', 'img/fondo-curvas.svg', 'img/intro-fondo.svg', 'img/intro-fondo.webp', 'img/fotos/cuando.jpg', 'img/fotos/seguro.jpg', 'img/fotos/pregunta.webp', 'img/fotos/cuida.jpg', 'img/fotos/gaviotin.jpg', 'img/fotos/nombre.jpg', 'img/fotos/preguntas.jpg', 'img/fotos/roca.jpg', 'img/fotos/salida.jpg', 'img/senuelos/jig.webp', 'sonidos/carrete.m4a?v=3', 'img/senuelos/slow.webp', 'img/senuelos/minnow.webp', 'img/senuelos/jerk.webp', 'img/senuelos/vinilo.webp', 'img/senuelos/crank.webp', 'img/senuelos/pluma.webp', 'img/senuelos/vib.webp', 'img/senuelos/paseante.webp', 'img/senuelos/popper.webp', 'img/senuelos/cuchara.webp', 'img/senuelos/bucktail.webp', 'img/senuelos/potera.webp', 'img/senuelos/sabiki.webp', 'img/senuelos/mosca.webp', 'img/nudos/palomar-1.webp', 'img/nudos/palomar-2.webp', 'img/nudos/palomar-3.webp', 'img/nudos/palomar-4.webp', 'img/nudos/clinch-1.webp', 'img/nudos/clinch-2.webp', 'img/nudos/clinch-3.webp', 'img/nudos/clinch-4.webp', 'img/nudos/clinch-5.webp', 'img/nudos/carrete-1.webp', 'img/nudos/carrete-2.webp', 'img/nudos/carrete-3.webp', 'img/nudos/carrete-4.webp', 'img/nudos/empate-1.webp', 'img/nudos/empate-2.webp', 'img/nudos/empate-3.webp', 'img/nudos/empate-4.webp', 'img/nudos/cirujano-1.webp', 'img/nudos/cirujano-2.webp', 'img/nudos/cirujano-3.webp', 'img/nudos/cirujano-4.webp'];

self.addEventListener('install', e => {
  e.waitUntil(caches.open(VERSION).then(c => c.addAll(BASE)).then(() => self.skipWaiting()));
});
self.addEventListener('activate', e => {
  e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => k !== VERSION).map(k => caches.delete(k)))).then(() => self.clients.claim()));
});
self.addEventListener('fetch', e => {
  const url = new URL(e.request.url);
  if (e.request.method !== 'GET') return;
  if (url.hostname.endsWith('open-meteo.com')) return; // siempre a la red; la app guarda la última respuesta
  const esFuente = url.hostname.includes('fonts.g') || url.hostname === 'cdnjs.cloudflare.com' || url.hostname === 'upload.wikimedia.org' || url.hostname === 'inaturalist-open-data.s3.amazonaws.com';
  if (url.origin === location.origin || esFuente) {
    // Red primero para la página (así llegan las actualizaciones), caché si no hay señal
    e.respondWith(
      fetch(e.request).then(r => {
        if (r.ok || r.type === 'opaque') { const copia = r.clone(); caches.open(VERSION).then(c => c.put(e.request, copia)); }
        return r;
      }).catch(() => caches.match(e.request).then(r => r || caches.match('index.html')))
    );
  }
});
