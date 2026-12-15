// Test: generateAiResponse membaca angka keuangan fresh dari SQLite sebelum sysPrompt dirakit.
const assert = require('assert');
const { createContext } = require('./harness');

const { ctx, storage, load } = createContext();
const calls = [];
let routes = {};

ctx.fetch = (url, opts) => {
  const method = (opts && opts.method) || 'GET';
  calls.push({ method, url, body: opts && opts.body });
  const match = routes[method + ' ' + url] || { status: 404, body: { error: 'not found' } };
  return Promise.resolve({
    ok: match.status >= 200 && match.status < 300,
    status: match.status,
    json: async () => match.body
  });
};

storage.setItem('duowallet_session_user', JSON.stringify({
  id: 'usr_rina', name: 'Rina', email: 'rina@example.com', role: 'user'
}));
load('app.js');

const DuoState = ctx.DuoState;
const UI = ctx.UI;

function baseState(balance) {
  return {
    currentUser: { id: 'usr_rina', name: 'Rina', email: 'rina@example.com', role: 'user' },
    wallets: [{ id: 'w1', name: 'Dompet', scope: 'personal', balance }],
    transactions: [],
    budgets: { personal: [], collab: [] },
    goals: { personal: [], collab: [] },
    bills: { personal: [], collab: [] }
  };
}

(async () => {
  // 1. Angka dari SQLite dipakai (menimpa memori lama); GET state terjadi sebelum /rag/query
  DuoState.data = baseState(1);
  DuoState._serverHydrated = true;
  UI._lastStateSource = 'memory';
  routes = {
    'GET /rag/state/usr_rina': { status: 200, body: { data: baseState(91000), updated_at: 'x' } },
    'POST /rag/query': { status: 200, body: { context: 'konteks kb', sources: [], engine: 'opensearch' } },
    'POST /api/chat': { status: 200, body: { message: { content: 'halo juga' } } }
  };
  calls.length = 0;
  const ans = await UI.generateAiResponse('halo');
  assert.strictEqual(ans, 'halo juga');
  assert.strictEqual(UI._lastStateSource, 'sqlite', 'stateSource harus sqlite');
  assert.strictEqual(DuoState.data.wallets[0].balance, 91000, 'data memori di-refresh dari SQLite');
  const iState = calls.findIndex(c => c.method === 'GET' && c.url === '/rag/state/usr_rina');
  const iQuery = calls.findIndex(c => c.method === 'POST' && c.url === '/rag/query');
  const iChat = calls.findIndex(c => c.method === 'POST' && c.url === '/api/chat');
  assert.ok(iState >= 0, 'harus ada GET /rag/state');
  assert.ok(iQuery > iState, 'state dibaca sebelum RAG query');
  assert.ok(iChat > iQuery, 'chat dipanggil setelah RAG');
  const chatBody = JSON.parse(calls[iChat].body);
  const sys = chatBody.messages[0].content;
  assert.ok(sys.includes(ctx.formatMoney(91000)), 'sysPrompt memuat saldo dari SQLite: ' + sys.slice(0, 220));

  // 2. Backend gagal -> fallback ke angka memori, tidak crash
  DuoState.data = baseState(12345);
  routes = {
    'GET /rag/state/usr_rina': { status: 500, body: { error: 'down' } },
    'POST /rag/query': { status: 503, body: {} },
    'POST /api/chat': { status: 503, body: {} }
  };
  calls.length = 0;
  const ans2 = await UI.generateAiResponse('halo');
  assert.strictEqual(UI._lastStateSource, 'memory');
  assert.strictEqual(DuoState.data.wallets[0].balance, 12345, 'data memori tidak ditimpa saat gagal');
  assert.ok(typeof ans2 === 'string' && ans2.length > 0, 'fallback offline tetap menjawab');
  assert.ok(!calls.some(c => c.url === '/api/chat' && c.method === 'POST' && JSON.parse(c.body).messages[0].content.includes(ctx.formatMoney(91000))),
    'tidak memakai angka lama saat refresh gagal');

  console.log('test_chat_state_fresh.js OK');
})().catch(err => {
  console.error(err);
  process.exit(1);
});
