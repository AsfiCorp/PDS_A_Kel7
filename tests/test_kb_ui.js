// Test: UI Knowledge Base (.md) — modal & tombol header chat ada; tanpa fitur hapus.
const assert = require('assert');
const fs = require('fs');
const path = require('path');
const { createContext } = require('./harness');

const root = path.join(__dirname, '..');
const html = fs.readFileSync(path.join(root, 'websitekeuangan-v2', 'index.html'), 'utf8');
const appJs = fs.readFileSync(path.join(root, 'websitekeuangan-v2', 'app.js'), 'utf8');

// 1. Markup modal & tombol di index.html
assert.ok(html.includes('id="kb-modal"'), 'modal KB harus ada di index.html');
assert.ok(html.includes('id="kb-file-input"'), 'input file .md harus ada');
assert.ok(html.includes('id="kb-files-list"'), 'daftar file KB harus ada');
assert.ok(html.includes('id="kb-upload-status"'), 'status upload harus ada');
assert.ok(html.includes('UI.openKbManager()'), 'tombol buka modal KB harus ada');
const openCount = (html.match(/UI\.openKbManager\(\)/g) || []).length;
assert.ok(openCount >= 2, 'tombol KB harus ada di header mobile & desktop (dapat ' + openCount + ')');
assert.ok(html.includes('id="ai-kb-btn"') && html.includes('id="desk-ai-kb-btn"'), 'id tombol KB mobile/desktop');
assert.ok(html.includes('UI.handleKbFilePick'), 'handler pilih fileterpasang');
assert.ok(/bukan/i.test(html) && html.includes('Vision'), 'harus ada keterangan pembeda dari Vision');
assert.ok(!/Hapus<\/button>/i.test(html) && !/deleteKbFile/i.test(html), 'tidak boleh ada tombol hapus dokumen KB');

// 2. Method UI di app.js
['openKbManager', 'closeKbManager', 'refreshKbFiles', 'handleKbFilePick', 'uploadKbFile', 'renderKbFiles']
  .forEach(fn => assert.ok(appJs.includes(fn + '('), `method ${fn} harus ada di app.js`));
assert.ok(appJs.includes('/ingest/files'), 'refreshKbFiles memanggil /ingest/files');
assert.ok(appJs.includes('/ingest`'), 'uploadKbFile memanggil POST /ingest');
assert.ok(!appJs.includes('DELETE'), 'tidak ada pemanggilan DELETE KB di app.js');
assert.ok(!appJs.includes('deleteKbFile'), 'tidak ada fitur hapus KB');

// 3. Method benar-benar terpasang di objek UI (dimuat lewat harness)
const { ctx, load } = createContext();
load('app.js');
const UI = ctx.UI;
assert.ok(UI, 'UI harus tersedia');
['openKbManager', 'closeKbManager', 'refreshKbFiles', 'handleKbFilePick', 'uploadKbFile', 'renderKbFiles']
  .forEach(fn => assert.strictEqual(typeof UI[fn], 'function', `UI.${fn} harus function`));
assert.strictEqual(typeof UI.deleteKbFile, 'undefined', 'UI.deleteKbFile tidak boleh ada');

// 4. renderKbFiles menampilkan file / empty state (tanpa tombol hapus)
UI.renderKbFiles([]);
UI.renderKbFiles([{ file: 'sop-baru.md', size: 2048, modified: '2026-12-15T00:00:00Z' }]);

console.log('test_kb_ui.js OK');
