/* 테스트용 supabase-js 흉내. 앱이 쓰는 부분만 있고, 진짜처럼 세션이 없으면 publishable 키를 Authorization에 넣음 */
window.supabase = { createClient(url, key, { global }) {
  const K = 'sb-' + new URL(url).hostname.split('.')[0] + '-auth-token', subs = [], bc = new BroadcastChannel(K), read = () => { try { return JSON.parse(localStorage.getItem(K)); } catch { return null; } };
  const emit = (e, s, far) => { subs.forEach(f => f(e, s)); if (!far) bc.postMessage([e, s]); }; bc.onmessage = m => emit(m.data[0], m.data[1], 1);
  const token = async () => (await auth.getSession()).data.session?.access_token || key;
  const f = async (path, o = {}) => { const h = new Headers(o.headers); h.set('apikey', key); if (!h.has('Authorization')) h.set('Authorization', 'Bearer ' + await token()); return global.fetch(url + path, { ...o, headers: h }); };
  const grant = async (type, body) => { try { const r = await f('/auth/v1/token?grant_type=' + type, { method: 'POST', body: JSON.stringify(body), headers: { Authorization: 'Bearer ' + key } }), j = await r.json(); if (!r.ok) return { data: { session: null }, error: { status: r.status, code: j.error_code, message: j.msg } }; const s = { ...j, expires_at: Date.now() / 1000 + j.expires_in }; localStorage.setItem(K, JSON.stringify(s)); return { data: { session: s }, error: null }; } catch (e) { return { data: { session: null }, error: { name: 'AuthRetryableFetchError', status: 0, message: e.message } }; } };
  const auth = {
    async getSession() { const s = read(); if (!s) return { data: { session: null }, error: null }; if (s.expires_at > Date.now() / 1000) return { data: { session: s }, error: null }; const r = await grant('refresh_token', { refresh_token: s.refresh_token }); if (r.error?.status) { localStorage.removeItem(K); emit('SIGNED_OUT', null); } return r; },
    onAuthStateChange(cb) { subs.push(cb); setTimeout(() => cb('INITIAL_SESSION', read())); },
    async signInWithPassword(b) { const r = await grant('password', b); if (!r.error) emit('SIGNED_IN', r.data.session); return r; },
    async signOut({ scope }) { try { await f('/auth/v1/logout?scope=' + scope, { method: 'POST' }); } catch (e) { return { error: e }; } localStorage.removeItem(K); emit('SIGNED_OUT', null); return { error: null }; }
  };
  const run = async (path, blob) => { try { const r = await f(path); return r.ok ? { data: blob ? await r.blob() : await r.json(), error: null, status: r.status } : { data: null, error: await r.json(), status: r.status }; } catch (e) { return { data: null, error: { message: String(e) }, status: 0 }; } };
  const from = t => { const p = new URLSearchParams(), q = { select: c => (p.set('select', c), q), gt: (c, v) => (p.append(c, 'gt.' + v), q), order: c => (p.set('order', c), q), limit: n => (p.set('limit', n), q), insert: () => ({ then: (a, b) => f('/rest/v1/' + t, { method: 'POST' }).then(a, b) }), then: (a, b) => run(`/rest/v1/${t}?${p}`).then(a, b) }; return q; };
  return { auth, from, storage: { from: b => ({ download: path => run(`/storage/v1/object/${b}/${path}`, 1) }) } };
} };
