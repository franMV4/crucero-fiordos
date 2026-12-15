// Guía sin cobertura: la página va primero por la red (siempre la última versión) y si no hay, de la caché;
// fotos, mapa y fuentes salen de la caché. Votos y previsión del tiempo van siempre por la red.
const C='crucero';
const PRE=['./','manifest.webmanifest','img/icono192.png','img/trollstigen.jpg','img/aguila.jpg','img/aksla.jpg','img/alnes.jpg','img/alt.png','img/alt2.png','img/artnouveau.jpg','img/atlanterhav.jpg','img/aurland.jpg','img/bici.jpg','img/borgund.jpg','img/briksdal.jpg','img/copenhague.jpg','img/dalsnibba.jpg','img/ebike.jpg','img/elbphil.jpg','img/ferrata.jpg','img/fjordsenter.jpg','img/flam.jpg','img/flamsbana.jpg','img/geirangerfjord.jpg','img/gudbrandsjuvet.jpg','img/hellesylt.jpg','img/hjorund.jpg','img/holstentor.jpg','img/icono.png','img/kayakflam.jpg','img/kayakgei.jpg','img/kiel.jpg','img/kielbici.jpg','img/kjosfossen.jpg','img/laboe.jpg','img/mapa.jpg','img/mapa2.jpg','img/muldal.jpg','img/naeroy.jpg','img/navegacion.jpg','img/nyhavn.jpg','img/otternes.jpg','img/rallarvegen.jpg','img/rib.jpg','img/rollo.jpg','img/sietehermanas.jpg','img/signalen.jpg','img/sirenita.jpg','img/skodje.jpg','img/stalheim.jpg','img/stegastein.jpg','img/storseter.jpg','img/sunnmore.jpg','img/undredal.jpg','img/vigra.jpg','img/vikingvalley.jpg','img/zipline.jpg'];
self.addEventListener('install',e=>{self.skipWaiting();e.waitUntil(caches.open(C).then(c=>c.addAll(PRE)))});
self.addEventListener('activate',e=>e.waitUntil(self.clients.claim()));
self.addEventListener('fetch',e=>{
 const r=e.request,u=new URL(r.url);
 if(r.method!=='GET'||/workers\.dev|open-meteo|:8787/.test(u.host))return;
 if(r.mode==='navigate'){e.respondWith(fetch(r).then(res=>{const cl=res.clone();caches.open(C).then(c=>c.put('./',cl));return res}).catch(()=>caches.match('./')));return}
 e.respondWith(caches.match(r).then(m=>m||fetch(r).then(res=>{if(res.ok||res.type==='opaque'){const cl=res.clone();caches.open(C).then(c=>c.put(r,cl))}return res})));
});
