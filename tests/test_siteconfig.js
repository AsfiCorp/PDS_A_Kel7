// Test: SiteConfig (branding, warna, fitur, persistensi)
const assert = require('assert');
const { createContext } = require('./harness');

const { ctx, storage, load } = createContext();
const SiteConfig = ctx.SiteConfig;
assert.ok(SiteConfig, 'SiteConfig harus tersedia');

// 1. Merge default + patch (features digabung, bukan ditimpa total)
const merged = SiteConfig.merge({ featuresEnabled: { aiCopilot: false } }, { appName: 'KampusWallet' });
assert.strictEqual(merged.appName, 'KampusWallet');
assert.strictEqual(merged.featuresEnabled.aiCopilot, false);
assert.strictEqual(merged.featuresEnabled.collabSpace, true, 'feature lain tetap default');

// 2. resolveVars mengembalikan warna efektif
const vars = SiteConfig.resolveVars({ primaryColor: '#123456', accentColor: '#654321' });
assert.strictEqual(vars.primary, '#123456');
assert.strictEqual(vars.accent, '#654321');
const fallbackVars = SiteConfig.resolveVars({});
assert.strictEqual(fallbackVars.primary, '#6366F1');

// 3. save/get round-trip ke localStorage
SiteConfig.save({ appName: 'DuoBaru', primaryColor: '#DB2777', featuresEnabled: { safeToSpend: false } });
assert.ok(storage.getItem(SiteConfig.KEY), 'config harus tersimpan');
const loaded = SiteConfig.get();
assert.strictEqual(loaded.appName, 'DuoBaru');
assert.strictEqual(loaded.primaryColor, '#DB2777');
assert.strictEqual(loaded.featuresEnabled.safeToSpend, false);
assert.strictEqual(loaded.featuresEnabled.aiCopilot, true);

// 4. isEnabled membaca toggle
assert.strictEqual(SiteConfig.isEnabled('safeToSpend'), false);
assert.strictEqual(SiteConfig.isEnabled('aiCopilot'), true);

// 5. darkMode & announcement tersimpan
SiteConfig.save({ darkMode: true, announcement: 'Maintenance 00:00 WIB' });
assert.strictEqual(SiteConfig.get().darkMode, true);
assert.strictEqual(SiteConfig.get().announcement, 'Maintenance 00:00 WIB');

// 6. Announcement harus di-escape sebelum dirender (anti-XSS)
const evil = '<img src=x onerror=alert(1)>';
const escaped = ctx.Security.escapeHtml(evil);
assert.ok(!escaped.includes('<img'), 'tag HTML harus di-escape');
assert.ok(escaped.includes('&lt;img'), 'escape menghasilkan entity');

// 7. reset mengembalikan default dan menghapus storage
const afterReset = SiteConfig.reset();
assert.strictEqual(afterReset.appName, 'DuoWallet');
assert.strictEqual(storage.getItem(SiteConfig.KEY), null);
assert.strictEqual(SiteConfig.get().featuresEnabled.aiCopilot, true);

// 8. Preset tema tersedia dan valid
['indigo', 'emerald', 'midnight', 'rose'].forEach(key => {
  assert.ok(SiteConfig.PRESETS[key], `preset ${key} harus ada`);
  assert.ok(/^#[0-9A-Fa-f]{6}$/.test(SiteConfig.PRESETS[key].primaryColor), 'warna preset valid');
});

// 9. applySiteConfig benar-benar mengubah CSS variable (regresi bug warna tidak berefek)
load('app.js');
const UI = ctx.UI;
assert.ok(UI && typeof UI.applySiteConfig === 'function', 'UI.applySiteConfig harus ada');
SiteConfig.save({ primaryColor: '#123456', accentColor: '#654321', darkMode: true, appName: 'BrandX' });
UI.applySiteConfig();
assert.strictEqual(ctx.__cssVars['--brand-primary'], '#123456', 'primary harus masuk ke CSS var');
assert.strictEqual(ctx.__cssVars['--brand-accent'], '#654321', 'accent harus masuk ke CSS var');
assert.strictEqual(ctx.__cssVars['--indigo'], '#123456', '--indigo harus ikut warna brand');
assert.strictEqual(ctx.__rootClasses['dark'], true, 'dark mode harus menambahkan class dark');
assert.ok(ctx.document.title.includes('BrandX'), 'judul dokumen mengikuti nama brand');

// 10. reset menghapus dark mode
SiteConfig.reset();
UI.applySiteConfig();
assert.strictEqual(ctx.__rootClasses['dark'], false, 'dark mode kembali off setelah reset');

console.log('test_siteconfig.js OK');
