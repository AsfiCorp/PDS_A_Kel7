// Menjalankan seluruh test frontend (zero-dependency):
//   node tests/run_all.js
const { execFileSync } = require('child_process');
const path = require('path');

const files = [
  'test_siteconfig.js',
  'test_rbac_guards.js',
  'test_user_crud.js',
  'test_chat_render.js',
  'test_admin_dashboard.js',
  'test_mode_guard.js',
  'test_state_sync.js',
  'test_chat_state_fresh.js',
  'test_kb_ui.js'
];

let failed = 0;
for (const file of files) {
  try {
    execFileSync(process.execPath, [path.join(__dirname, file)], { stdio: 'inherit' });
  } catch (e) {
    failed += 1;
    console.error(`FAILED: ${file}`);
  }
}

if (failed) {
  console.error(`\n${failed} dari ${files.length} file test gagal.`);
  process.exit(1);
}
console.log(`\nSemua ${files.length} file test lulus.`);
