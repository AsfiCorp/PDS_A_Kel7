// Test: sinkronisasi state.js -> backend SQLite (/rag/state, /rag/users, /rag/site-config)
// serta fallback localStorage saat backend gagal.
const assert = require('assert');
const { createContext } = require('./harness');

const { ctx, storage } = createContext();
let routes = {};
const calls = [];

const fetchStub = (url, opts) => {
  const method = (opts && opts.method) || 'GET';
  calls.push({ method, url, body: opts && opts.body });
  const match = routes[method + ' ' + url] || { status: 404, body: { error: 'not found' } };
  return Promise.resolve({
    ok: match.status >= 200 && match.status < 300,
    status: match.status,
    json: async () => match.body
  });
};
ctx.fetch = fetchStub;

function tick() {
  return new Promise(resolve => setImmediate(resolve));
}

async function main() {
  const api = ctx.DuoStateApi;
  const DuoState = ctx.DuoState;
  const DuoAuth = ctx.DuoAuth;
  const SiteConfig = ctx.SiteConfig;
  assert.ok(api && DuoState && DuoAuth && SiteConfig, 'API global tersedia');

  // Sesi aktif: Rina (dipakai persist/pushServerState untuk menentukan user_id)
  storage.setItem('duowallet_session_user', JSON.stringify({
    id: 'usr_rina', name: 'Rina', email: 'rina@example.com', role: 'user'
  }));

  // 1. getState saat backend belum punya state (404) -> exists false
  routes = {};
  let res = await api.getState('usr_x');
  assert.strictEqual(res.exists, false);
  assert.strictEqual(res.status, 404);

  // 2. Migrasi one-time: 404 + ada data lokal -> PUT data lokal ke server
  routes = {};
  calls.length = 0;
  const localData = { wallets: [{ id: 'w1', balance: 777 }], transactions: [] };
  storage.setItem('duowallet_v2_data_usr_rina', JSON.stringify(localData));
  DuoState.data = localData;
  DuoState._serverHydrated = false;
  await DuoState.hydrateFromServer({ id: 'usr_rina' });
  await tick();
  const putMig = calls.find(c => c.method === 'PUT' && c.url === '/rag/state/usr_rina');
  assert.ok(putMig, 'migrasi harus mengirim PUT /rag/state/usr_rina');
  assert.strictEqual(JSON.parse(putMig.body).data.wallets[0].balance, 777);
  assert.strictEqual(DuoState._serverHydrated, true);

  // 3. Hidrasi dari server: data server menimpa data lokal + cache localStorage
  routes = {
    'GET /rag/state/usr_rina': {
      status: 200,
      body: { data: { wallets: [{ id: 'wS', balance: 999 }], transactions: [] }, updated_at: '2026-01-01T00:00:00Z' }
    }
  };
  DuoState._serverHydrated = false;
  await DuoState.hydrateFromServer({ id: 'usr_rina' });
  assert.strictEqual(DuoState.data.wallets[0].balance, 999);
  assert.strictEqual(JSON.parse(storage.getItem('duowallet_v2_data_usr_rina')).wallets[0].balance, 999);

  // 4. persist() menulis localStorage dan (setelah hydrated) mengirim PUT state
  calls.length = 0;
  routes['PUT /rag/state/usr_rina'] = { status: 200, body: { ok: true } };
  DuoState.data.wallets[0].balance = 1234;
  DuoState.persist();
  DuoState.pushServerState();
  await tick();
  const putState = calls.find(c => c.method === 'PUT' && c.url === '/rag/state/usr_rina');
  assert.ok(putState, 'pushServerState harus PUT state');
  assert.strictEqual(JSON.parse(putState.body).data.wallets[0].balance, 1234);

  // 5. saveUsers menyimpan cache lokal + PUT /rag/users
  calls.length = 0;
  routes['PUT /rag/users'] = { status: 200, body: { ok: true, count: 1 } };
  DuoAuth.saveUsers([{ id: 'usr_a', name: 'A', email: 'a@x.com', role: 'user', password: 'pw' }]);
  await tick();
  assert.ok(calls.some(c => c.method === 'PUT' && c.url === '/rag/users'), 'saveUsers harus PUT /rag/users');
  assert.ok(storage.getItem('duowallet_users'), 'cache users lokal tetap ditulis');

  // 6. hydrate users dari DB kosong -> seed dengan DEFAULT_USERS
  calls.length = 0;
  storage.removeItem('duowallet_users');
  routes['GET /rag/users'] = { status: 200, body: { users: [] } };
  routes['PUT /rag/users'] = { status: 200, body: { ok: true } };
  await DuoAuth.hydrateFromServer();
  await tick();
  const seedCall = calls.find(c => c.method === 'PUT' && c.url === '/rag/users');
  assert.ok(seedCall, 'DB users kosong harus di-seed');
  assert.ok(JSON.parse(seedCall.body).users.length > 0, 'seed berisi DEFAULT_USERS');

  // 7. SiteConfig.save -> localStorage + PUT /rag/site-config
  calls.length = 0;
  routes['PUT /rag/site-config'] = { status: 200, body: { ok: true } };
  const savedCfg = SiteConfig.save({ appName: 'DuoWallet Test' });
  await tick();
  assert.strictEqual(savedCfg.appName, 'DuoWallet Test');
  const putCfg = calls.find(c => c.method === 'PUT' && c.url === '/rag/site-config');
  assert.ok(putCfg, 'SiteConfig.save harus PUT /rag/site-config');
  assert.strictEqual(JSON.parse(putCfg.body).value.appName, 'DuoWallet Test');

  // 8. Fallback: fetch gagal total -> persist() tidak throw, data lokal tetap tersimpan
  const origWarn = console.warn;
  console.warn = () => {};
  ctx.fetch = () => Promise.reject(new Error('network down'));
  DuoState.data.wallets[0].balance = 42;
  DuoState.persist();
  DuoState.pushServerState();
  DuoAuth.saveUsers(DuoAuth.getUsers());
  SiteConfig.save({ appName: 'Offline' });
  await tick();
  console.warn = origWarn;
  assert.strictEqual(JSON.parse(storage.getItem('duowallet_v2_data_usr_rina')).wallets[0].balance, 42);
  assert.strictEqual(SiteConfig.get().appName, 'Offline');

  // 9. refreshFromServer: ambil state fresh dari SQLite -> data memori + cache localStorage
  ctx.fetch = fetchStub;
  calls.length = 0;
  routes = {
    'GET /rag/state/usr_rina': {
      status: 200,
      body: { data: { wallets: [{ id: 'wF', balance: 5555 }], transactions: [] }, updated_at: '2026-01-02T00:00:00Z' }
    }
  };
  DuoState._serverHydrated = true;
  const refreshed = await DuoState.refreshFromServer();
  assert.strictEqual(refreshed, true, 'refreshFromServer harus true saat server 200');
  assert.strictEqual(DuoState.data.wallets[0].balance, 5555);
  assert.strictEqual(JSON.parse(storage.getItem('duowallet_v2_data_usr_rina')).wallets[0].balance, 5555);

  // 10. refreshFromServer flush save tertunda dulu (PUT sebelum GET)
  calls.length = 0;
  DuoState.data.wallets[0].balance = 6666;
  DuoState._saveTimer = 123;
  routes['PUT /rag/state/usr_rina'] = { status: 200, body: { ok: true } };
  routes['GET /rag/state/usr_rina'] = {
    status: 200,
    body: { data: { wallets: [{ id: 'wF', balance: 6666 }], transactions: [] }, updated_at: '2026-01-02T00:00:01Z' }
  };
  await DuoState.refreshFromServer();
  const iPut = calls.findIndex(c => c.method === 'PUT' && c.url === '/rag/state/usr_rina');
  const iGet = calls.findIndex(c => c.method === 'GET' && c.url === '/rag/state/usr_rina');
  assert.ok(iPut >= 0 && iGet > iPut, 'PUT save tertunda harus dikirim sebelum GET');
  assert.strictEqual(JSON.parse(calls[iPut].body).data.wallets[0].balance, 6666);
  assert.strictEqual(DuoState._saveTimer, null, 'timer debounce harus dibersihkan');

  // 11. refreshFromServer gagal (404) -> false, data memori tidak ditimpa
  calls.length = 0;
  routes = {};
  DuoState.data.wallets[0].balance = 7777;
  const refreshedFail = await DuoState.refreshFromServer();
  assert.strictEqual(refreshedFail, false);
  assert.strictEqual(DuoState.data.wallets[0].balance, 7777);

  console.log('test_state_sync.js OK');
}

main().catch(err => {
  console.error(err);
  process.exit(1);
});
