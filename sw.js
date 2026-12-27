// LotPage 오프라인 실행용. 온라인이면 항상 최신 파일을 받고, 연결이 안 될 때만 저장본을 쓴다.
// 같은 도메인의 다른 앱 캐시는 건드리지 않도록 이름에 접두사를 붙인다.
const CACHE = 'lotpage-app-v2';
// 로그인 라이브러리. 주소에 버전이 박혀 있어 내용이 바뀌지 않으므로 저장본을 먼저 씀 (index.html의 LIB와 같은 주소여야 함)
const LIB = 'https://cdn.jsdelivr.net/npm/@supabase/supabase-js@2.121.0/dist/umd/supabase.js';
self.addEventListener('install', e => e.waitUntil(caches.open(CACHE).then(c => Promise.all([c.add(new Request('./', { cache: 'reload' })), c.add(new Request(LIB, { mode: 'cors', credentials: 'omit' })).catch(() => {})])).then(() => self.skipWaiting())));
self.addEventListener('activate', e => e.waitUntil(caches.keys().then(k => Promise.all(k.filter(n => n.startsWith('lotpage-app-') && n !== CACHE).map(n => caches.delete(n)))).then(() => self.clients.claim())));
self.addEventListener('fetch', e => {
  if (e.request.url === LIB) { e.respondWith((async () => { const c = await caches.open(CACHE), hit = await c.match(LIB); if (hit) return hit; const r = await fetch(e.request); if (r.ok) await c.put(LIB, r.clone()); return r; })()); return; }
  // 그 밖에는 화면 열기만 처리.
  if (e.request.mode !== 'navigate') return;
  e.respondWith((async () => {
    const cache = await caches.open(CACHE), stop = new AbortController(), t = setTimeout(() => stop.abort(), 5000);
    try {
      const res = await fetch(self.registration.scope, { cache: 'no-cache', signal: stop.signal });
      if (!res.ok) throw 0;
      await cache.put('./', res.clone());
      return res;
    } catch (err) { return (await cache.match('./')) || fetch(e.request); }
    finally { clearTimeout(t); }
  })());
});
