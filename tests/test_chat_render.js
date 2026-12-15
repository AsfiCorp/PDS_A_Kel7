// Test: renderer chat bersama (DuoChat) — typing dots, sources, aksi, XSS
const assert = require('assert');
const { createContext } = require('./harness');

const { ctx, load } = createContext();
load('app.js');

const DuoChat = ctx.DuoChat;
const UI = ctx.UI;
assert.ok(DuoChat, 'DuoChat harus tersedia');
assert.ok(UI, 'UI harus tersedia');

// 1. Loading state → typing dots (bukan teks "...")
const typing = DuoChat.renderMessage({ role: 'assistant', text: '...', isLoading: true }, 0, false);
assert.ok(typing.includes('ai-typing'), 'harus render indikator typing');
assert.ok(!typing.includes('>...<'), 'tidak boleh render teks "..." mentah');

// 2. Jawaban bot dengan sumber RAG → chip sumber + skor persen
const withSources = DuoChat.renderMessage({
  role: 'assistant',
  text: 'Kuota **17** mahasiswa.',
  time: '10:30',
  sources: [
    { source: 'beasiswa-unggulan-nusantara.md > Ketentuan Umum', score: 0.8395 },
    { source: 'sop-cuti-akademik.md', score: 0.41 }
  ]
}, 1, true);

assert.ok(withSources.includes('ai-source-chip'), 'harus ada chip sumber');
assert.ok(withSources.includes('beasiswa-unggulan-nusantara.md'), 'nama file sumber tampil');
assert.ok(withSources.includes('84%'), 'skor dibulatkan ke persen');
assert.ok(withSources.includes('Salin'), 'tombol salin ada');
assert.ok(withSources.includes('Ulangi'), 'tombol ulangi ada untuk jawaban terakhir');
assert.ok(withSources.includes('<strong>17</strong>'), 'markdown bold dirender');

// 3. Pesan user tidak punya tombol aksi / sumber
const userMsg = DuoChat.renderMessage({ role: 'user', text: 'Halo', time: '10:29' }, 0, false);
assert.ok(userMsg.includes('ai-bubble-user'));
assert.ok(!userMsg.includes('ai-msg-actions'), 'pesan user tanpa aksi');
assert.ok(!userMsg.includes('ai-source-chip'));

// 4. XSS: teks berbahaya harus di-escape
const evil = DuoChat.renderMessage({ role: 'assistant', text: '<img src=x onerror=alert(1)>' }, 2, false);
assert.ok(!evil.includes('<img'), 'tag HTML mentah tidak boleh lolos');
assert.ok(evil.includes('&lt;img'), 'harus ter-escape');

// 5. Bukan jawaban terakhir → tombol Ulangi tidak muncul
const notLast = DuoChat.renderMessage({ role: 'assistant', text: 'Jawaban lama' }, 3, false);
assert.ok(notLast.includes('Salin'));
assert.ok(!notLast.includes('Ulangi'), 'Ulangi hanya pada jawaban terakhir');

// 6. Riwayat kosong → empty state elegan
const container = { innerHTML: '', scrollTop: 0, scrollHeight: 0 };
DuoChat.renderMessages(container, []);
assert.ok(container.innerHTML.includes('ai-empty-state'));
assert.ok(container.innerHTML.includes('ai-empty-orb'));

// 7. renderMessages menandai jawaban terakhir dengan tombol Ulangi
DuoChat.renderMessages(container, [
  { role: 'user', text: 'Q1', time: '1' },
  { role: 'assistant', text: 'A1', time: '2' },
  { role: 'user', text: 'Q2', time: '3' },
  { role: 'assistant', text: 'A2', time: '4' }
]);
assert.strictEqual((container.innerHTML.match(/Ulangi/g) || []).length, 1, 'hanya satu tombol Ulangi');

// 8. setAiBusy mengatur flag & tidak crash tanpa DOM
UI.setAiBusy(true);
assert.strictEqual(ctx.DuoState.isAiBusy, true);
UI.setAiBusy(false);
assert.strictEqual(ctx.DuoState.isAiBusy, false);

// 9. handleAiInputKeydown: Enter submit, Shift+Enter tidak
let submitted = 0;
const enterEvent = { key: 'Enter', shiftKey: false, preventDefault() { this.prevented = true; } };
UI.handleAiInputKeydown(enterEvent, () => { submitted += 1; });
assert.strictEqual(submitted, 1);
assert.strictEqual(enterEvent.prevented, true);

const shiftEnter = { key: 'Enter', shiftKey: true, preventDefault() { this.prevented = true; } };
UI.handleAiInputKeydown(shiftEnter, () => { submitted += 1; });
assert.strictEqual(submitted, 1, 'Shift+Enter tidak submit');
assert.ok(!shiftEnter.prevented, 'Shift+Enter tidak di-prevent');

// 10-12. Alur submit bersama (sumber, jawaban basi, isolasi antar-akun)
(async () => {
  // 10. Submit menambahkan jawaban + sumber RAG
  ctx.UI.generateAiResponse = async () => {
    ctx.UI._lastChatMeta = { sources: [{ source: 'sop.md', score: 0.9 }] };
    return 'jawaban uji';
  };
  ctx.DuoState.aiChatHistory = [];
  await ctx.DuoChat.submit('halo', null);
  assert.strictEqual(ctx.DuoState.aiChatHistory.length, 2, 'user + assistant');
  assert.strictEqual(ctx.DuoState.aiChatHistory[1].text, 'jawaban uji');
  assert.strictEqual(ctx.DuoState.aiChatHistory[1].sources.length, 1, 'sumber terpasang di pesan');

  // 11. Jawaban basi tidak boleh masuk bila riwayat dibersihkan saat request berjalan
  ctx.UI.generateAiResponse = async () => 'jawaban basi';
  ctx.DuoState.aiChatHistory = [];
  const pending = ctx.DuoChat.submit('halo', null);
  ctx.DuoState.aiChatHistory = []; // simulasi "Hapus riwayat" saat loading
  await pending;
  assert.ok(!ctx.DuoState.aiChatHistory.some(m => m.text === 'jawaban basi'),
    'jawaban basi tidak boleh muncul tanpa pertanyaan');

  // 12. Ganti akun mengosongkan riwayat chat & status busy
  ctx.DuoState.aiChatHistory = [{ role: 'user', text: 'saldo rahasia Rina' }];
  ctx.DuoState.isAiBusy = true;
  ctx.DuoAuth.setCurrentUser({ id: 'usr_dimas', name: 'Dimas', email: 'dimas@example.com', role: 'user' });
  assert.strictEqual(ctx.DuoState.aiChatHistory.length, 0, 'riwayat user lama harus hilang');
  assert.strictEqual(ctx.DuoState.isAiBusy, false, 'status busy harus reset');

  console.log('test_chat_render.js OK');
})().catch((err) => {
  console.error(err);
  process.exit(1);
});
