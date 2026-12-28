// Only this project's app shell. Never intercept audio, ranges, API calls or other Pages apps.
const prefix='tongting-shell-',key=prefix+'20261228-player-4'
const files=['./','index.html','scripture.js','assets/editorial.css?v=ae4230a6','manifest.webmanifest','assets/reading.woff2','icon-180.png','icon-192.png','icon-512.png',
 ...['hero-lily-collage','olive-branch-wide','olive-branch-small','gold-brushstroke','paper',...Array.from({length:36},(_,i)=>'cover-'+i)].map(x=>'assets/'+x+'.webp')]
const absolute=f=>new URL(f,self.registration.scope).href
const urls=new Map([...files,'occ-bible.json'].map(f=>[absolute(f).split('?')[0],absolute(f)]))
self.addEventListener('install',e=>e.waitUntil((async()=>{
 const c=await caches.open(key)
 await c.addAll(files.slice(0,5))
 await Promise.allSettled(files.slice(5).map(f=>c.add(f)))
 await self.skipWaiting()
})()))
self.addEventListener('activate',e=>e.waitUntil((async()=>{
 for(const k of await caches.keys())if(k.startsWith(prefix)&&k!==key)await caches.delete(k)
 await self.clients.claim()
})()))
self.addEventListener('fetch',e=>{
 const r=e.request,u=new URL(r.url);u.search=''
 if(r.method!=='GET'||r.headers.has('range')||!urls.has(u.href))return
 e.respondWith((async()=>{
  const c=await caches.open(key)
  try{
   const res=await fetch(r)
   if(res.ok&&res.status===200)try{await c.put(urls.get(u.href),res.clone())}catch{}
   return res
  }catch{return await c.match(urls.get(u.href))||Response.error()}
 })())
})
