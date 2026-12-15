// Test: CRUD user & kata sandi (DuoAuth) dengan localStorage stub
const assert = require('assert');
const { createContext } = require('./harness');

const { ctx, storage } = createContext();
const DuoAuth = ctx.DuoAuth;

const initialCount = DuoAuth.getUsers().length;

// 1. Tambah user baru
let res = DuoAuth.addUser({ name: 'Citra', email: 'citra@example.com', password: 'rahasia1', role: 'admin_finance' });
assert.strictEqual(res.success, true, res.message);
assert.strictEqual(DuoAuth.getUsers().length, initialCount + 1);
assert.strictEqual(res.user.roleLabel, 'Admin Fitur A (Keuangan)');
assert.ok(storage.getItem('duowallet_users'), 'users harus tersimpan');

// 2. Email duplikat ditolak
res = DuoAuth.addUser({ name: 'Citra 2', email: 'citra@example.com', password: 'rahasia1', role: 'user' });
assert.strictEqual(res.success, false);

// 3. Update profil (nama & email) + role label ikut berubah
res = DuoAuth.updateUser(res.user ? res.user.id : DuoAuth.getUsers().find(u => u.email === 'citra@example.com').id, {
  name: 'Citra Lestari',
  email: 'citra.lestari@example.com',
  role: 'admin_ai'
});
assert.strictEqual(res.success, true, res.message);
assert.strictEqual(res.user.name, 'Citra Lestari');
assert.strictEqual(res.user.roleLabel, 'Admin Fitur B (Copilot & AI)');

const citra = DuoAuth.getUsers().find(u => u.email === 'citra.lestari@example.com');
assert.ok(citra, 'user hasil update harus ada');

// 4. Email bentrok dengan akun lain ditolak
res = DuoAuth.updateUser(citra.id, { email: 'rina@example.com' });
assert.strictEqual(res.success, false);

// 5. Ubah kata sandi: sandi lama salah
res = DuoAuth.changePassword(citra.id, 'salah', 'barubaru1');
assert.strictEqual(res.success, false);
assert.ok(/lama/i.test(res.message));

// 6. Ubah kata sandi: sandi baru terlalu pendek
res = DuoAuth.changePassword(citra.id, 'rahasia1', '123');
assert.strictEqual(res.success, false);

// 7. Ubah kata sandi berhasil
res = DuoAuth.changePassword(citra.id, 'rahasia1', 'barubaru1');
assert.strictEqual(res.success, true);
assert.strictEqual(DuoAuth.getUsers().find(u => u.id === citra.id).password, 'barubaru1');

// 8. Reset password oleh super admin
res = DuoAuth.resetPassword(citra.id, 'reset1234');
assert.strictEqual(res.success, true);
assert.strictEqual(DuoAuth.getUsers().find(u => u.id === citra.id).password, 'reset1234');
res = DuoAuth.resetPassword(citra.id, '123');
assert.strictEqual(res.success, false);

// 9. Tidak dapat menurunkan Super Admin terakhir lewat updateUser
const superUser = DuoAuth.getUsers().find(u => u.role === 'super_admin');
res = DuoAuth.updateUser(superUser.id, { role: 'user' });
assert.strictEqual(res.success, false);
assert.ok(/terakhir/i.test(res.message));

// 10. Hapus user: tidak boleh diri sendiri
res = DuoAuth.deleteUser(superUser.id, superUser.id);
assert.strictEqual(res.success, false);

// 11. Hapus user biasa + data keuangannya
storage.setItem('duowallet_v2_data_' + citra.id, JSON.stringify({ transactions: [] }));
res = DuoAuth.deleteUser(citra.id, superUser.id);
assert.strictEqual(res.success, true);
assert.ok(!DuoAuth.getUsers().some(u => u.id === citra.id));
assert.strictEqual(storage.getItem('duowallet_v2_data_' + citra.id), null, 'data user ikut terhapus');

console.log('test_user_crud.js OK');
