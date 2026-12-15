// Test: markup & perilaku dashboard admin S46 (regresi layout rusak + RBAC tab)
const assert = require('assert');
const { createContext } = require('./harness');

const { ctx, load, storage } = createContext();
load('admin.js');

const Screens = ctx.Screens;
const DuoAuth = ctx.DuoAuth;
assert.ok(Screens && typeof Screens.renderS46 === 'function', 'renderS46 harus ada');

function loginAs(email) {
  const user = DuoAuth.getUsers().find(u => u.email === email);
  assert.ok(user, `akun ${email} harus ada`);
  storage.setItem('duowallet_session_user', JSON.stringify(user));
  return user;
}

function assertBalancedDivs(html, label) {
  const open = (html.match(/<div\b/g) || []).length;
  const close = (html.match(/<\/div>/g) || []).length;
  assert.strictEqual(open, close, `${label}: jumlah <div> (${open}) harus sama dengan </div> (${close})`);
}

// 1. Super Admin: semua tab tersedia, markup seimbang
loginAs('admin@duowallet.com');
let html = Screens.renderS46();
assertBalancedDivs(html, 'super admin');
['📊 Overview', '🎨 UI Website', '👥 Pengguna & RBAC', '🧩 Fitur', '🗂️ Data User', '💰 Audit Keuangan', '🤖 DuoAI']
  .forEach(label => assert.ok(html.includes(label), `tab "${label}" harus tampil`));
assert.ok(html.includes('admin-tabs'), 'harus memakai kelas admin-tabs');
assert.ok(html.includes('Admin Control Center'));
assert.ok(!html.includes('trycloudflare'), 'tidak boleh ada tunnel kadaluarsa hardcoded');
assert.ok(!html.includes('</div>\n      </div>\n\n      <div class="feed-body'), 'struktur layout lama tidak boleh kembali');

// 2. Tab Users: form CRUD + proteksi role
ctx.DuoState.adminTab = 'users';
html = Screens.renderS46();
assertBalancedDivs(html, 'users tab');
assert.ok(html.includes('id="admin-user-name"'), 'form tambah user ada');
assert.ok(html.includes('adminChangeRole('), 'dropdown role ada');
assert.ok(html.includes('adminResetUserPassword('), 'tombol reset password ada');
assert.ok(html.includes('Super Admin terakhir tidak dapat diturunkan'), 'catatan guard tampil');

// 3. Tab Features: semua switch fitur
ctx.DuoState.adminTab = 'features';
html = Screens.renderS46();
assertBalancedDivs(html, 'features tab');
['feat-ai', 'feat-collab', 'feat-s2s', 'feat-chips', 'feat-export']
  .forEach(id => assert.ok(html.includes(`id="${id}"`), `switch ${id} harus ada`));

// 4. Tab Data: tabel data user + pratinjau
ctx.DuoState.adminTab = 'data';
html = Screens.renderS46();
assertBalancedDivs(html, 'data tab');
assert.ok(html.includes('admin-user-data-preview'), 'panel pratinjau ada');
assert.ok(html.includes('adminResetUserData('), 'aksi reset data ada');
assert.ok(html.includes('adminExportUserData('), 'aksi ekspor data ada');

// 5. Admin Keuangan: hanya tab finance (tidak boleh lihat users/features/data)
loginAs('admin.finance@duowallet.com');
ctx.DuoState.adminTab = 'finance';
html = Screens.renderS46();
assertBalancedDivs(html, 'finance admin');
assert.ok(html.includes('💰 Audit Keuangan'));
assert.ok(!html.includes('👥 Pengguna & RBAC'), 'admin keuangan tidak boleh melihat tab users');
assert.ok(!html.includes('🧩 Fitur'), 'admin keuangan tidak boleh melihat tab fitur');
assert.ok(html.includes('TOTAL PEMASUKAN'), 'ringkasan audit tampil');

// 6. Admin AI: hanya tab AI
loginAs('admin.ai@duowallet.com');
ctx.DuoState.adminTab = 'ai';
html = Screens.renderS46();
assertBalancedDivs(html, 'ai admin');
assert.ok(html.includes('🤖 DuoAI'));
assert.ok(!html.includes('👥 Pengguna & RBAC'));
assert.ok(html.includes('id="admin-ai-endpoint"'), 'form endpoint ada');

// 7. User biasa: akses ditolak
loginAs('rina@example.com');
html = Screens.renderS46();
assert.ok(html.includes('Akses Ditolak'), 'user biasa harus ditolak');
assert.ok(!html.includes('Admin Control Center'));

console.log('test_admin_dashboard.js OK');
