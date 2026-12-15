// Test: guard RBAC (super admin terakhir, hapus diri sendiri, validasi user)
const assert = require('assert');
const { createContext } = require('./harness');

const { ctx } = createContext();
const DuoAuth = ctx.DuoAuth;
assert.ok(DuoAuth, 'DuoAuth harus tersedia');

const users = [
  { id: 'u1', name: 'A', email: 'a@x.com', role: 'super_admin' },
  { id: 'u2', name: 'B', email: 'b@x.com', role: 'user' }
];

// 1. Hitung super admin
assert.strictEqual(DuoAuth.countSuperAdmins(users), 1);

// 2. Super admin terakhir tidak boleh diturunkan
let g = DuoAuth.canModifyRole(users, 'u1', 'user');
assert.strictEqual(g.allowed, false);
assert.ok(/terakhir/i.test(g.message));

// 3. Dengan 2 super admin, penurunan diperbolehkan
const twoSupers = users.concat([{ id: 'u3', name: 'C', email: 'c@x.com', role: 'super_admin' }]);
g = DuoAuth.canModifyRole(twoSupers, 'u1', 'user');
assert.strictEqual(g.allowed, true);

// 4. Role tidak valid ditolak
g = DuoAuth.canModifyRole(users, 'u2', 'dewa');
assert.strictEqual(g.allowed, false);

// 5. Target tidak ditemukan
g = DuoAuth.canModifyRole(users, 'nope', 'user');
assert.strictEqual(g.allowed, false);

// 6. Tidak boleh menghapus diri sendiri
g = DuoAuth.canDeleteUser(users, 'u1', 'u1');
assert.strictEqual(g.allowed, false);
assert.ok(/sendiri/i.test(g.message));

// 7. Tidak boleh menghapus super admin terakhir
g = DuoAuth.canDeleteUser(users, 'u1', 'u2');
assert.strictEqual(g.allowed, false);

// 8. Hapus user biasa diperbolehkan
g = DuoAuth.canDeleteUser(users, 'u2', 'u1');
assert.strictEqual(g.allowed, true);

// 9. Validasi user baru
let v = DuoAuth.validateNewUser(users, { name: 'D', email: 'b@x.com', password: 'secret1', role: 'user' });
assert.strictEqual(v.ok, false, 'email duplikat ditolak');

v = DuoAuth.validateNewUser(users, { name: 'D', email: 'd@x.com', password: '123', role: 'user' });
assert.strictEqual(v.ok, false, 'password pendek ditolak');

v = DuoAuth.validateNewUser(users, { name: 'D', email: 'bukan-email', password: 'secret1', role: 'user' });
assert.strictEqual(v.ok, false, 'email invalid ditolak');

v = DuoAuth.validateNewUser(users, { name: '', email: 'd@x.com', password: 'secret1', role: 'user' });
assert.strictEqual(v.ok, false, 'nama kosong ditolak');

v = DuoAuth.validateNewUser(users, { name: 'Dewi', email: 'Dewi@X.com', password: 'secret1', role: 'admin_ai' });
assert.strictEqual(v.ok, true);
assert.strictEqual(v.email, 'dewi@x.com', 'email dinormalisasi lowercase');

console.log('test_rbac_guards.js OK');
