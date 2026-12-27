/**
 * Stocktier Global — Cloudflare Worker backend (D1) + static asset pass-through.
 *
 * API routes (same contract as mini-apps/stocktier/app.py so one front-end works with both):
 *   GET  /api/load                             fixed metadata
 *   GET  /api/stats                            visitor counter (unique per browser / day, KST)
 *   GET  /api/community?market=kr&ticker=005930 votes, my vote, comments, signed-in user
 *   POST /api/auth                              quick sign-in (provider + nickname + consent) -> session cookie
 *   POST /api/vote                              agree / disagree (sign-in required)
 *   POST /api/comment                           add comment (sign-in required, max 500 chars)
 *   POST /api/comment/edit                      edit own comment
 *   POST /api/comment/delete                    delete own comment (soft delete)
 *   POST /api/account/delete                    erase my own community records (privacy withdrawal)
 *
 * Everything outside /api/* is served from the static assets binding (ASSETS).
 * The D1 schema is created on the first API request (ensureSchema), so no manual SQL is needed.
 */

const PROVIDERS = ['x', 'google', 'kakao', 'naver', 'apple'];
const MARKETS = ['kr', 'us', 'jp', 'hk', 'tw', 'in', 'ca', 'au', 'eu', 'id'];
const TICKER_RE = /^[0-9A-Za-z.\-]{1,20}$/;
const MAX_COMMENT = 500;
const MAX_NICK = 20;
const MAX_BODY_CHARS = 64 * 1024;
const RATE_LIMIT_PER_HOUR = 20;
const COMMENT_PAGE = 80;
const COOKIE_NAME = 'st_uid';
const COOKIE_MAX_AGE = 60 * 60 * 24 * 365; // 1 year

/* ---------------- first-visit market geo hint ---------------- */
/* Worker runs first on / and /index.html (wrangler.jsonc run_worker_first) and adds
   <meta name="cf-country" content="KR"> from request.cf.country so the board's inline script can
   auto-select the visitor's market on the very first paint (no extra request). Unmapped countries are
   omitted here and the client falls back to navigator.languages → timezone → US. */
const MARKET_BY_CC = { US: 'US', KR: 'KR', JP: 'JP', HK: 'HK', TW: 'TW', IN: 'IN', CA: 'CA', AU: 'AU', ID: 'ID' };
const EU_CC = ['AT','BE','BG','HR','CY','CZ','DK','EE','FI','FR','DE','GR','HU','IE','IT','LV','LT','LU','MT','NL','PL','PT','RO','SK','SI','ES','SE','GB','CH','NO'];

function marketForCountry(cc) {
  const c = String(cc || '').toUpperCase();
  if (!/^[A-Z]{2}$/.test(c)) return '';
  if (MARKET_BY_CC[c]) return MARKET_BY_CC[c];
  if (EU_CC.indexOf(c) >= 0) return 'EU';
  return '';
}

const SCHEMA = [
  `CREATE TABLE IF NOT EXISTS visitors (
     uid TEXT NOT NULL,
     day TEXT NOT NULL,
     first_ts TEXT,
     last_ts TEXT,
     PRIMARY KEY (uid, day)
   )`,
  `CREATE TABLE IF NOT EXISTS users (
     uid TEXT PRIMARY KEY,
     provider TEXT NOT NULL,
     nickname TEXT NOT NULL,
     agree_age INTEGER NOT NULL,
     agree_privacy INTEGER NOT NULL,
     agree_terms INTEGER NOT NULL,
     agreed_at TEXT NOT NULL,
     created_at TEXT NOT NULL
   )`,
  `CREATE TABLE IF NOT EXISTS votes (
     market TEXT NOT NULL,
     ticker TEXT NOT NULL,
     uid TEXT NOT NULL,
     vote TEXT NOT NULL,
     created_at TEXT NOT NULL,
     updated_at TEXT NOT NULL,
     PRIMARY KEY (market, ticker, uid)
   )`,
  `CREATE TABLE IF NOT EXISTS comments (
     id INTEGER PRIMARY KEY AUTOINCREMENT,
     market TEXT NOT NULL,
     ticker TEXT NOT NULL,
     uid TEXT NOT NULL,
     author TEXT NOT NULL,
     provider TEXT NOT NULL,
     body TEXT NOT NULL,
     created_at TEXT NOT NULL,
     deleted INTEGER NOT NULL DEFAULT 0,
     edited_at TEXT
   )`,
  `CREATE INDEX IF NOT EXISTS idx_comments_ticker ON comments(market, ticker, id)`,
  `CREATE INDEX IF NOT EXISTS idx_votes_ticker ON votes(market, ticker)`
];

let schemaPromise = null;

/** Create tables on the first request of the isolate (idempotent — safe across isolates). */
function ensureSchema(db) {
  if (!schemaPromise) {
    schemaPromise = (async () => {
      for (const sql of SCHEMA) await db.prepare(sql).run();
    })().catch((err) => {
      schemaPromise = null;
      throw err;
    });
  }
  return schemaPromise;
}

/* ---------------- helpers ---------------- */

function kstNow(offsetMs = 0) {
  const iso = new Date(Date.now() + 9 * 3600 * 1000 + offsetMs).toISOString();
  return { day: iso.slice(0, 10), stamp: iso.slice(0, 16).replace('T', ' ') };
}

function getCookie(request, name) {
  const raw = request.headers.get('Cookie') || '';
  for (const part of raw.split(';')) {
    const i = part.indexOf('=');
    if (i < 0) continue;
    if (part.slice(0, i).trim() === name) {
      try { return decodeURIComponent(part.slice(i + 1).trim()); } catch (e) { return ''; }
    }
  }
  return '';
}

function newUid() {
  try {
    if (globalThis.crypto && typeof globalThis.crypto.randomUUID === 'function') {
      return globalThis.crypto.randomUUID().replace(/-/g, '');
    }
  } catch (e) {}
  const bytes = new Uint8Array(16);
  globalThis.crypto.getRandomValues(bytes);
  return Array.from(bytes, (b) => b.toString(16).padStart(2, '0')).join('');
}

/** Identity: mini-app host supplies X-User; the website uses the st_uid cookie; new visitors get one. */
function resolveUid(request) {
  const h = (request.headers.get('X-User') || '').trim();
  if (h && /^[A-Za-z0-9_.:@\-]{1,120}$/.test(h)) return { uid: h, fresh: null };
  const c = getCookie(request, COOKIE_NAME);
  if (c && /^[A-Za-z0-9_\-]{8,64}$/.test(c)) return { uid: c, fresh: null };
  return { uid: newUid(), fresh: true };
}

function jsonResponse(body, status, opts) {
  const headers = new Headers({
    'Content-Type': 'application/json; charset=utf-8',
    'Cache-Control': 'no-store'
  });
  if (opts && opts.setUid) {
    headers.append(
      'Set-Cookie',
      `${COOKIE_NAME}=${opts.setUid}; Max-Age=${COOKIE_MAX_AGE}; Path=/; HttpOnly; SameSite=Lax${opts.secure ? '; Secure' : ''}`
    );
  }
  return new Response(JSON.stringify(body), { status: status || 200, headers });
}

async function readJsonBody(request) {
  let txt = '';
  try { txt = await request.text(); } catch (e) { return { data: {} }; }
  if (txt.length > MAX_BODY_CHARS) return { tooLarge: true };
  try {
    const j = JSON.parse(txt);
    return { data: (j && typeof j === 'object' && !Array.isArray(j)) ? j : {} };
  } catch (e) {
    return { data: {} };
  }
}

function normMT(rawMarket, rawTicker) {
  return { market: String(rawMarket == null ? '' : rawMarket).trim().toLowerCase(), ticker: String(rawTicker == null ? '' : rawTicker).trim() };
}

function validMT(m, t) {
  return MARKETS.indexOf(m) >= 0 && TICKER_RE.test(t || '');
}

function parseCommentId(v) {
  const n = Number(v);
  return Number.isInteger(n) && n > 0 ? n : null;
}

function nonEmptyNick(nickname) {
  if (nickname.length < 1 || nickname.length > MAX_NICK) return false;
  // reject control characters
  for (let i = 0; i < nickname.length; i++) {
    const c = nickname.charCodeAt(i);
    if (c < 32 || c === 127) return false;
  }
  return true;
}

/* ---------------- data access ---------------- */

async function getUser(db, uid) {
  const row = await db.prepare('SELECT nickname, provider FROM users WHERE uid=?').bind(uid).first();
  return row ? { nickname: row.nickname, provider: row.provider } : null;
}

async function communityPayload(db, market, ticker, uid) {
  const [voteRes, mineRes, cmtRes, userRes] = await db.batch([
    db.prepare(
      "SELECT COALESCE(SUM(CASE WHEN vote='agree' THEN 1 ELSE 0 END),0) AS agree, " +
      "COALESCE(SUM(CASE WHEN vote='disagree' THEN 1 ELSE 0 END),0) AS disagree " +
      'FROM votes WHERE market=? AND ticker=?'
    ).bind(market, ticker),
    db.prepare('SELECT vote FROM votes WHERE market=? AND ticker=? AND uid=?').bind(market, ticker, uid),
    db.prepare(
      'SELECT id, author, provider, body, created_at, edited_at, uid FROM comments ' +
      'WHERE market=? AND ticker=? AND deleted=0 ORDER BY id DESC LIMIT ?'
    ).bind(market, ticker, COMMENT_PAGE),
    db.prepare('SELECT nickname, provider FROM users WHERE uid=?').bind(uid)
  ]);
  const voteRow = (voteRes.results && voteRes.results[0]) || { agree: 0, disagree: 0 };
  const agree = Number(voteRow.agree) || 0;
  const disagree = Number(voteRow.disagree) || 0;
  const mineRow = mineRes.results && mineRes.results[0];
  const userRow = userRes.results && userRes.results[0];
  const rows = cmtRes.results || [];
  return {
    ok: true,
    votes: { agree: agree, disagree: disagree, total: agree + disagree },
    mine: mineRow ? mineRow.vote : null,
    user: userRow ? { nickname: userRow.nickname, provider: userRow.provider } : null,
    comments: rows.map((r) => ({
      id: r.id,
      author: r.author,
      provider: r.provider,
      body: r.body,
      created_at: r.created_at,
      edited: !!r.edited_at,
      edited_at: r.edited_at || null,
      mine: r.uid === uid
    }))
  };
}

/* ---------------- API handlers ---------------- */

async function handleApi(request, env) {
  const url = new URL(request.url);
  const path = url.pathname.replace(/\/+$/, '');
  const method = (request.method || 'GET').toUpperCase();
  const db = env.DB;
  const secure = url.protocol === 'https:';
  const ident = resolveUid(request);
  const uid = ident.uid;

  const reply = (body, status) => jsonResponse(body, status || 200, { setUid: ident.fresh ? uid : null, secure });
  const fail = (code, message, status) => reply({ ok: false, error: code, message: message }, status || 400);

  if (!db) return reply({ ok: false, error: 'server_error', message: 'Database binding is missing' }, 500);

  try {
    await ensureSchema(db);
    const now = kstNow();

    if (path === '/api/load') {
      if (method !== 'GET') return fail('method_not_allowed', 'Method not allowed', 405);
      return reply({ ok: true, service: 'Stocktier Global', site: 'stocktierglobal.com', scoring_version: 'v6-global-1.0' });
    }

    if (path === '/api/stats') {
      if (method !== 'GET') return fail('method_not_allowed', 'Method not allowed', 405);
      await db.prepare(
        'INSERT INTO visitors(uid, day, first_ts, last_ts) VALUES(?,?,?,?) ' +
        'ON CONFLICT(uid, day) DO UPDATE SET last_ts=excluded.last_ts'
      ).bind(uid, now.day, now.stamp, now.stamp).run();
      const [todayRes, totalRes] = await db.batch([
        db.prepare('SELECT COUNT(*) AS c FROM visitors WHERE day=?').bind(now.day),
        db.prepare('SELECT COUNT(*) AS c FROM visitors')
      ]);
      const today = Number((todayRes.results && todayRes.results[0] && todayRes.results[0].c) || 0);
      const total = Number((totalRes.results && totalRes.results[0] && totalRes.results[0].c) || 0);
      return reply({ ok: true, today: today, total: total, date: now.day });
    }

    if (path === '/api/community') {
      if (method !== 'GET') return fail('method_not_allowed', 'Method not allowed', 405);
      const mt = normMT(url.searchParams.get('market'), url.searchParams.get('ticker'));
      if (!validMT(mt.market, mt.ticker)) return fail('bad_request', 'market 또는 ticker 값이 올바르지 않습니다.', 400);
      return reply(await communityPayload(db, mt.market, mt.ticker, uid));
    }

    if (path === '/api/auth') {
      if (method !== 'POST') return fail('method_not_allowed', 'Method not allowed', 405);
      const parsed = await readJsonBody(request);
      if (parsed.tooLarge) return fail('too_large', 'Request body too large', 413);
      const data = parsed.data;
      const provider = String(data.provider == null ? '' : data.provider).trim().toLowerCase();
      const nickname = String(data.nickname == null ? '' : data.nickname).trim();
      if (PROVIDERS.indexOf(provider) < 0) return fail('bad_provider', '로그인 제공자를 선택해 주세요.', 400);
      if (!nonEmptyNick(nickname)) return fail('bad_nickname', '닉네임을 1~20자로 입력해 주세요.', 400);
      if (!(data.agree_age === true && data.agree_privacy === true && data.agree_terms === true)) {
        return fail('consent_required', '필수 동의 항목(만 14세 이상·개인정보 수집 및 이용·이용약관)에 모두 동의해야 합니다.', 400);
      }
      await db.prepare(
        'INSERT INTO users(uid, provider, nickname, agree_age, agree_privacy, agree_terms, agreed_at, created_at) ' +
        'VALUES(?,?,?,?,?,?,?,?) ON CONFLICT(uid) DO UPDATE SET provider=excluded.provider, nickname=excluded.nickname, ' +
        'agree_age=excluded.agree_age, agree_privacy=excluded.agree_privacy, agree_terms=excluded.agree_terms, agreed_at=excluded.agreed_at'
      ).bind(uid, provider, nickname, 1, 1, 1, now.stamp, now.stamp).run();
      await db.prepare('UPDATE comments SET author=?, provider=? WHERE uid=? AND deleted=0')
        .bind(nickname, provider, uid).run();
      return reply({ ok: true, user: { nickname: nickname, provider: provider } });
    }

    if (path === '/api/vote') {
      if (method !== 'POST') return fail('method_not_allowed', 'Method not allowed', 405);
      const parsed = await readJsonBody(request);
      if (parsed.tooLarge) return fail('too_large', 'Request body too large', 413);
      const data = parsed.data;
      const mt = normMT(data.market, data.ticker);
      const vote = String(data.vote == null ? '' : data.vote).trim().toLowerCase();
      if (!validMT(mt.market, mt.ticker)) return fail('bad_request', 'market 또는 ticker 값이 올바르지 않습니다.', 400);
      if (vote !== 'agree' && vote !== 'disagree') return fail('bad_vote', 'vote 값은 agree 또는 disagree 여야 합니다.', 400);
      const user = await getUser(db, uid);
      if (!user) return fail('auth_required', '간편로그인이 필요합니다.', 401);
      await db.prepare(
        'INSERT INTO votes(market, ticker, uid, vote, created_at, updated_at) VALUES(?,?,?,?,?,?) ' +
        'ON CONFLICT(market, ticker, uid) DO UPDATE SET vote=excluded.vote, updated_at=excluded.updated_at'
      ).bind(mt.market, mt.ticker, uid, vote, now.stamp, now.stamp).run();
      return reply({ ok: true, community: await communityPayload(db, mt.market, mt.ticker, uid) });
    }

    if (path === '/api/comment') {
      if (method !== 'POST') return fail('method_not_allowed', 'Method not allowed', 405);
      const parsed = await readJsonBody(request);
      if (parsed.tooLarge) return fail('too_large', 'Request body too large', 413);
      const data = parsed.data;
      const mt = normMT(data.market, data.ticker);
      const body = String(data.body == null ? '' : data.body).trim();
      if (!validMT(mt.market, mt.ticker)) return fail('bad_request', 'market 또는 ticker 값이 올바르지 않습니다.', 400);
      if (!body) return fail('empty', '댓글 내용을 입력해 주세요.', 400);
      if (body.length > MAX_COMMENT) return fail('too_long', '댓글은 최대 500자까지 입력할 수 있습니다.', 400);
      const user = await getUser(db, uid);
      if (!user) return fail('auth_required', '간편로그인이 필요합니다.', 401);
      const cutoff = kstNow(-3600 * 1000).stamp;
      const recentRow = await db.prepare('SELECT COUNT(*) AS c FROM comments WHERE uid=? AND created_at>=?')
        .bind(uid, cutoff).first();
      if (Number((recentRow && recentRow.c) || 0) >= RATE_LIMIT_PER_HOUR) {
        return fail('rate_limited', '짧은 시간에 댓글을 너무 많이 작성했습니다. 잠시 후 다시 시도해 주세요.', 429);
      }
      await db.prepare(
        'INSERT INTO comments(market, ticker, uid, author, provider, body, created_at) VALUES(?,?,?,?,?,?,?)'
      ).bind(mt.market, mt.ticker, uid, user.nickname, user.provider, body, now.stamp).run();
      return reply({ ok: true, community: await communityPayload(db, mt.market, mt.ticker, uid) });
    }

    if (path === '/api/comment/edit' || path === '/api/comment/delete') {
      if (method !== 'POST') return fail('method_not_allowed', 'Method not allowed', 405);
      const parsed = await readJsonBody(request);
      if (parsed.tooLarge) return fail('too_large', 'Request body too large', 413);
      const data = parsed.data;
      const mt = normMT(data.market, data.ticker);
      const cid = parseCommentId(data.id);
      if (cid == null) return fail('bad_request', '댓글 id가 올바르지 않습니다.', 400);
      if (!validMT(mt.market, mt.ticker)) return fail('bad_request', 'market 또는 ticker 값이 올바르지 않습니다.', 400);
      const isEdit = path === '/api/comment/edit';
      let body = '';
      if (isEdit) {
        body = String(data.body == null ? '' : data.body).trim();
        if (!body) return fail('empty', '댓글 내용을 입력해 주세요.', 400);
        if (body.length > MAX_COMMENT) return fail('too_long', '댓글은 최대 500자까지 입력할 수 있습니다.', 400);
      }
      const user = await getUser(db, uid);
      if (!user) return fail('auth_required', '간편로그인이 필요합니다.', 401);
      const row = await db.prepare(
        'SELECT id, uid FROM comments WHERE id=? AND market=? AND ticker=? AND deleted=0'
      ).bind(cid, mt.market, mt.ticker).first();
      if (!row) return fail('not_found', '댓글을 찾을 수 없습니다.', 404);
      if (row.uid !== uid) {
        return fail('forbidden', isEdit ? '본인 댓글만 수정할 수 있습니다.' : '본인 댓글만 삭제할 수 있습니다.', 403);
      }
      if (isEdit) {
        await db.prepare('UPDATE comments SET body=?, edited_at=? WHERE id=? AND uid=? AND deleted=0')
          .bind(body, now.stamp, cid, uid).run();
      } else {
        await db.prepare("UPDATE comments SET deleted=1, body='' WHERE id=? AND uid=? AND deleted=0")
          .bind(cid, uid).run();
      }
      return reply({ ok: true, community: await communityPayload(db, mt.market, mt.ticker, uid) });
    }

    if (path === '/api/account/delete') {
      if (method !== 'POST') return fail('method_not_allowed', 'Method not allowed', 405);
      await db.prepare('DELETE FROM comments WHERE uid=?').bind(uid).run();
      await db.prepare('DELETE FROM votes WHERE uid=?').bind(uid).run();
      await db.prepare('DELETE FROM users WHERE uid=?').bind(uid).run();
      await db.prepare('DELETE FROM visitors WHERE uid=?').bind(uid).run();
      return reply({ ok: true });
    }

    return fail('not_found', 'Not found', 404);
  } catch (err) {
    console.error('[api_error]', path, err && err.stack ? err.stack : String(err));
    return reply({ ok: false, error: 'server_error', message: 'Server error' }, 500);
  }
}

export default {
  async fetch(request, env) {
    const url = new URL(request.url);
    if (url.pathname === '/api' || url.pathname.startsWith('/api/')) {
      return handleApi(request, env);
    }
    if (env && env.ASSETS && typeof env.ASSETS.fetch === 'function') {
      const res = await env.ASSETS.fetch(request);
      try {
        const isDoc = request.method === 'GET' && (url.pathname === '/' || url.pathname === '/index.html');
        const ct = res.headers.get('Content-Type') || '';
        const cc = request.cf && typeof request.cf.country === 'string' ? request.cf.country.toUpperCase() : '';
        if (isDoc && res.status === 200 && ct.indexOf('text/html') >= 0 && marketForCountry(cc)
            && typeof HTMLRewriter !== 'undefined') {
          const headers = new Headers(res.headers);
          headers.set('Cache-Control', 'private, max-age=0, must-revalidate');
          headers.delete('Content-Length');
          headers.delete('cf-cache-status');
          return new HTMLRewriter()
            .on('head', { element(el) { el.append('<meta name="cf-country" content="' + cc + '">', { html: true }); } })
            .transform(new Response(res.body, { status: res.status, statusText: res.statusText, headers }));
        }
      } catch (e) {
        console.error('[geo_hint]', e && e.stack ? e.stack : String(e));
      }
      return res;
    }
    return new Response('Not found', { status: 404 });
  }
};
