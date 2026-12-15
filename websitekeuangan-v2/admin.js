// DuoWallet Admin Control Center & Screen S46 (RBAC, Live Customizer, Data Manager)
window.Screens = window.Screens || {};

window.AdminUserStateCache = window.AdminUserStateCache || {};

function adminReadStoredUser(userId) {
  try {
    const cached = window.AdminUserStateCache && window.AdminUserStateCache[userId];
    if (cached) return cached;
    const raw = localStorage.getItem('duowallet_v2_data_' + userId);
    return raw ? JSON.parse(raw) : null;
  } catch (e) {
    return null;
  }
}

function adminSummaryFromData(data) {
  if (!data) return { exists: false, personal: 0, collab: 0, txCount: 0 };
  const wallets = data.wallets || [];
  return {
    exists: true,
    personal: wallets.filter(w => w.scope === 'personal').reduce((s, w) => s + (w.balance || 0), 0),
    collab: wallets.filter(w => w.scope === 'collab').reduce((s, w) => s + (w.balance || 0), 0),
    txCount: (data.transactions || []).length
  };
}

function adminUserDataSummary(userId) {
  return adminSummaryFromData(adminReadStoredUser(userId));
}

/** Ambil state user dari backend SQLite (GET /rag/state/<id>); fallback localStorage. */
function adminFetchStoredUser(userId) {
  return new Promise(resolve => {
    const fallback = () => resolve(adminReadStoredUser(userId));
    if (window.DuoStateApi && typeof window.DuoStateApi.getState === 'function') {
      window.DuoStateApi.getState(userId).then(res => {
        if (res && res.exists && res.data) {
          window.AdminUserStateCache[userId] = res.data;
          return resolve(res.data);
        }
        fallback();
      }).catch(fallback);
    } else {
      fallback();
    }
  });
}

function adminUserRowsHtml(users) {
  return (users || []).map(u => {
    const sum = adminUserDataSummary(u.id);
    return `
                  <tr>
                    <td style="font-weight:600;">${Security.escapeHtml(u.name)}<div class="text-xs text-secondary" style="font-weight:400;">${Security.escapeHtml(u.email)}</div></td>
                    <td>${sum.exists ? '<span class="badge badge-success">Ada</span>' : '<span class="badge badge-neutral">Belum ada</span>'}</td>
                    <td style="text-align:right;">${sum.exists ? formatMoney(sum.personal) : '—'}</td>
                    <td style="text-align:right;">${sum.exists ? formatMoney(sum.collab) : '—'}</td>
                    <td style="text-align:right;">${sum.exists ? sum.txCount : '—'}</td>
                    <td style="text-align:right;white-space:nowrap;">
                      <button type="button" class="btn-xs btn-outline" onclick="UI.adminViewUserData('${u.id}')">Lihat</button>
                      <button type="button" class="btn-xs btn-outline" onclick="UI.adminExportUserData('${u.id}')">Ekspor</button>
                      <button type="button" class="btn-xs btn-outline" onclick="UI.adminWipeUserTransactions('${u.id}')">Hapus TX</button>
                      <button type="button" class="btn-xs btn-danger" onclick="UI.adminResetUserData('${u.id}')">Reset</button>
                    </td>
                  </tr>`;
  }).join('');
}

function adminPreloadUserStates(users) {
  return Promise.all((users || []).map(u => adminFetchStoredUser(u.id)));
}

Screens.renderS46 = function () {
  const user = (window.DuoAuth && DuoAuth.getCurrentUser()) || (DuoState.data && DuoState.data.currentUser) || { role: 'super_admin', name: 'Admin' };
  const role = user.role || 'user';

  if (!['super_admin', 'admin_finance', 'admin_ai'].includes(role)) {
    return `
      <div class="screen form-screen">
        <div class="screen-header">
          <button class="icon-btn" onclick="Router.navigate('S12')"><span class="material-symbols-rounded">arrow_back</span></button>
          <h3>Akses Ditolak</h3>
          <div style="width:24px;"></div>
        </div>
        <div class="form-body text-center mt-6">
          <span class="material-symbols-rounded text-danger" style="font-size:56px;">block</span>
          <h4 class="mt-2">Hak Akses Tidak Mencukupi</h4>
          <p class="text-xs text-secondary mt-1">Halaman ini hanya dapat diakses oleh Administrator (Super Admin, Admin Keuangan, atau Admin AI).</p>
          <button class="btn btn-primary mt-4" onclick="Router.navigate('S12')">Kembali ke Dashboard Pengguna</button>
        </div>
      </div>
    `;
  }

  const isSuper = role === 'super_admin';
  const isFinance = role === 'admin_finance' || isSuper;
  const isAiAdmin = role === 'admin_ai' || isSuper;

  const allowedTabs = [];
  if (isSuper) allowedTabs.push('overview', 'ui', 'users', 'features', 'data');
  if (isFinance) allowedTabs.push('finance');
  if (isAiAdmin) allowedTabs.push('ai');

  let currentTab = DuoState.adminTab || allowedTabs[0] || 'overview';
  if (!allowedTabs.includes(currentTab)) currentTab = allowedTabs[0] || 'overview';

  const site = window.SiteConfig ? SiteConfig.get() : ((DuoState.data && DuoState.data.siteConfig) || {});
  const users = window.DuoAuth ? DuoAuth.getUsers() : [];

  const tabBtn = (key, label) => `
    <button type="button" class="btn-xs ${currentTab === key ? 'btn-primary' : 'btn-outline'}"
      onclick="DuoState.adminTab='${key}';Router.navigate('S46');setTimeout(function(){ if(window.UI&&UI.refreshAiRuntimeStatus) UI.refreshAiRuntimeStatus(); },60);">
      ${label}
    </button>`;

  return `
    <div class="screen admin-shell">
      <div class="admin-header">
        <div>
          <h3>
            <span class="material-symbols-rounded">admin_panel_settings</span>
            Admin Control Center
            <span class="admin-role-badge">${Security.escapeHtml(user.roleLabel || DuoAuth.roleLabel(role))}</span>
          </h3>
          <div class="admin-sub">Masuk sebagai ${Security.escapeHtml(user.name || '-')} · ${Security.escapeHtml(user.email || '-')}</div>
        </div>
        <div class="flex items-center gap-2">
          <button type="button" class="btn-xs btn-outline" onclick="UI.exportAdminPdf()">
            <span class="material-symbols-rounded icon-xs">picture_as_pdf</span> Cetak PDF
          </button>
          <button type="button" class="btn-xs btn-danger" onclick="UI.logOut()">Keluar</button>
        </div>
      </div>

      <div class="admin-tabs">
        ${isSuper ? tabBtn('overview', '📊 Overview') : ''}
        ${isSuper ? tabBtn('ui', '🎨 UI Website') : ''}
        ${isSuper ? tabBtn('users', '👥 Pengguna & RBAC') : ''}
        ${isSuper ? tabBtn('features', '🧩 Fitur') : ''}
        ${isSuper ? tabBtn('data', '🗂️ Data User') : ''}
        ${isFinance ? tabBtn('finance', '💰 Audit Keuangan') : ''}
        ${isAiAdmin ? tabBtn('ai', '🤖 DuoAI') : ''}
      </div>

      <div class="admin-body" id="admin-panel-content">
        ${window.renderAdminTab ? window.renderAdminTab(currentTab, { user, role, isSuper, isFinance, isAiAdmin, site, users }) : ''}
      </div>
    </div>
  `;
};

window.renderAdminTab = function (tab, ctx) {
  if (tab === 'overview' && ctx.isSuper) {
    const txTotal = (DuoState.data.transactions || []).length;
    const pBal = DuoState.getPersonalBalance();
    const cBal = DuoState.getCollabBalance();
    const endpoint = (localStorage.getItem('duoai_endpoint') || '').replace(/\/+$/, '') || 'same-origin (/api via nginx)';
    const activeFeatures = Object.entries(ctx.site.featuresEnabled || {})
      .filter(([, v]) => v !== false)
      .map(([k]) => k);

    return `
      <div class="stats-grid" style="margin-bottom:16px;">
        <div class="admin-stat">
          <div class="text-xs text-secondary font-semibold">TOTAL PENGGUNA</div>
          <div class="text-xl font-bold mt-1 text-indigo">${ctx.users.length} Akun</div>
          <span class="text-xs text-secondary">${ctx.users.filter(u => u.role === 'super_admin').length} Super Admin</span>
        </div>
        <div class="admin-stat">
          <div class="text-xs text-secondary font-semibold">TRANSAKSI (AKUN AKTIF)</div>
          <div class="text-xl font-bold mt-1 text-teal">${txTotal} Entri</div>
          <span class="text-xs text-secondary">Ledger tersinkronisasi</span>
        </div>
        <div class="admin-stat">
          <div class="text-xs text-secondary font-semibold">LIKUIDITAS (AKUN AKTIF)</div>
          <div class="text-xl font-bold mt-1 text-purple">${formatMoney(pBal + cBal)}</div>
          <span class="text-xs text-secondary">Pribadi ${formatMoney(pBal)} · Bersama ${formatMoney(cBal)}</span>
        </div>
        <div class="admin-stat">
          <div class="text-xs text-secondary font-semibold">DUOAI RUNTIME</div>
          <div class="text-xl font-bold mt-1">
            <span id="admin-ai-runtime" style="color:var(--secondary);">MEMERIKSA...</span>
          </div>
          <span class="text-xs text-secondary" id="admin-ai-runtime-sub">${Security.escapeHtml(endpoint)}</span>
        </div>
      </div>

      <div class="card p-4 mb-4">
        <h4 class="m-0 mb-2">Hierarki Hak Akses (RBAC)</h4>
        <div style="display:grid;gap:8px;">
          <div class="p-2" style="background:rgba(220,38,38,0.06);border-left:4px solid #DC2626;border-radius:8px;">
            <strong>👑 Super Admin</strong>: akses penuh — UI website, pengguna & role, fitur, data user, audit keuangan, AI endpoint.
          </div>
          <div class="p-2" style="background:rgba(5,150,105,0.06);border-left:4px solid #059669;border-radius:8px;">
            <strong>💰 Admin Keuangan</strong>: audit mutasi, saldo pribadi & bersama, ekspor laporan.
          </div>
          <div class="p-2" style="background:rgba(124,58,237,0.06);border-left:4px solid #7C3AED;border-radius:8px;">
            <strong>🤖 Admin Copilot/AI</strong>: endpoint AI, uji koneksi runtime, kebijakan privasi prompt.
          </div>
        </div>
      </div>

      <div class="card p-4">
        <h4 class="m-0 mb-2">Status Fitur Aktif</h4>
        <div class="flex flex-wrap gap-2">
          ${activeFeatures.length
            ? activeFeatures.map(f => `<span class="badge badge-success">${Security.escapeHtml(f)}</span>`).join('')
            : '<span class="text-xs text-secondary">Semua fitur dimatikan.</span>'}
        </div>
        <p class="text-xs text-secondary mt-2 m-0">Ubah di tab <strong>Fitur</strong>. Perubahan langsung terlihat oleh pengguna.</p>
      </div>
    `;
  }

  if (tab === 'ui' && ctx.isSuper) {
    const s = ctx.site || {};
    const presets = (window.SiteConfig && SiteConfig.PRESETS) || {};
    return `
      <div class="card p-4">
        <h4 class="m-0">🎨 Modifikasi Tampilan Website</h4>
        <p class="text-xs text-secondary mt-1 mb-4">Perubahan langsung diterapkan, tersimpan permanen, dan berlaku untuk semua akun di browser ini.</p>

        <form onsubmit="event.preventDefault(); UI.handleSaveSiteConfig();" style="display:grid;gap:12px;">
          <div class="admin-form-grid">
            <label class="form-group">
              <span>Nama Brand / Aplikasi</span>
              <input type="text" id="cfg-app-name" maxlength="40" value="${Security.escapeHtml(s.appName || 'DuoWallet')}" />
            </label>
            <label class="form-group">
              <span>Tagline / Slogan</span>
              <input type="text" id="cfg-tagline" maxlength="80" value="${Security.escapeHtml(s.tagline || '')}" />
            </label>
          </div>

          <label class="form-group">
            <span>Banner Pengumuman (muncul di atas aplikasi)</span>
            <input type="text" id="cfg-announcement" maxlength="140" placeholder="Contoh: Pemeliharaan server pukul 00:00 WIB" value="${Security.escapeHtml(s.announcement || '')}" />
          </label>

          <div class="admin-form-grid">
            <label class="form-group">
              <span>Warna Utama (Primary)</span>
              <input type="color" id="cfg-primary-color" value="${s.primaryColor || '#6366F1'}" style="height:42px;cursor:pointer;padding:4px;" oninput="UI.previewThemeColor()" />
            </label>
            <label class="form-group">
              <span>Warna Aksen (Accent)</span>
              <input type="color" id="cfg-accent-color" value="${s.accentColor || '#10B981'}" style="height:42px;cursor:pointer;padding:4px;" oninput="UI.previewThemeColor()" />
            </label>
          </div>

          <div class="admin-toggle-row">
            <div>
              <strong class="text-sm">Dark Mode</strong>
              <div class="text-xs text-secondary">Tema gelap untuk seluruh antarmuka.</div>
            </div>
            <label class="admin-switch">
              <input type="checkbox" id="cfg-dark-mode" ${s.darkMode ? 'checked' : ''} onchange="UI.toggleDarkMode(this.checked)" />
              <span></span>
            </label>
          </div>

          <div>
            <div class="text-xs font-semibold text-secondary mb-1">Preset Tema</div>
            <div class="admin-preset-row">
              ${Object.entries(presets).map(([key, p]) => `
                <button type="button" class="admin-preset" onclick="UI.applyThemePreset('${key}')">
                  <span class="admin-preset-swatch" style="background:${p.primaryColor};"></span>
                  ${Security.escapeHtml(p.label)}
                </button>`).join('')}
            </div>
          </div>

          <div class="flex gap-2 mt-2 flex-wrap">
            <button type="submit" class="btn btn-primary">
              <span class="material-symbols-rounded">save</span> Terapkan Perubahan UI
            </button>
            <button type="button" class="btn btn-outline" onclick="UI.resetSiteConfig()">
              <span class="material-symbols-rounded">restart_alt</span> Kembalikan Default
            </button>
          </div>
        </form>
      </div>
    `;
  }

  if (tab === 'users' && ctx.isSuper) {
    const me = ctx.user || {};
    return `
      <div class="card p-4 mb-4">
        <h4 class="m-0" id="admin-user-form-title">➕ Tambah Pengguna Baru</h4>
        <p class="text-xs text-secondary mt-1 mb-3">Super Admin dapat membuat akun, mengubah role, mereset kata sandi, dan menghapus akun.</p>
        <form id="admin-user-form" onsubmit="event.preventDefault(); UI.adminSaveUser();" style="display:grid;gap:10px;">
          <input type="hidden" id="admin-user-id" value="" />
          <div class="admin-form-grid">
            <label class="form-group">
              <span>Nama Lengkap</span>
              <input type="text" id="admin-user-name" maxlength="40" required />
            </label>
            <label class="form-group">
              <span>Email</span>
              <input type="email" id="admin-user-email" maxlength="60" required />
            </label>
            <label class="form-group">
              <span>Kata Sandi (min. 6)</span>
              <input type="password" id="admin-user-password" maxlength="40" placeholder="Kosongkan jika tidak diubah" />
            </label>
            <label class="form-group">
              <span>Role</span>
              <select id="admin-user-role">
                <option value="user">Regular User</option>
                <option value="admin_finance">Admin Fitur A (Keuangan)</option>
                <option value="admin_ai">Admin Fitur B (Copilot & AI)</option>
                <option value="super_admin">Super Admin</option>
              </select>
            </label>
          </div>
          <div class="flex gap-2 flex-wrap">
            <button type="submit" class="btn btn-primary" id="admin-user-save-btn">
              <span class="material-symbols-rounded icon-xs">person_add</span> Tambah Pengguna
            </button>
            <button type="button" class="btn btn-outline" onclick="UI.adminResetUserForm()">
              <span class="material-symbols-rounded">cleaning_services</span> Bersihkan Form
            </button>
          </div>
        </form>
      </div>

      <div class="card p-4">
        <h4 class="m-0 mb-2">👥 Daftar Pengguna</h4>
        <div class="admin-table-wrap">
          <table class="admin-table">
            <thead>
              <tr>
                <th>Nama</th>
                <th>Email</th>
                <th>Kata Sandi</th>
                <th>Role</th>
                <th style="text-align:right;">Aksi</th>
              </tr>
            </thead>
            <tbody>
              ${ctx.users.map(u => `
                <tr>
                  <td style="font-weight:600;">
                    ${Security.escapeHtml(u.name)}
                    ${u.id === me.id ? '<span class="badge badge-neutral" style="font-size:9px;margin-left:4px;">Anda</span>' : ''}
                  </td>
                  <td style="font-family:monospace;">${Security.escapeHtml(u.email)}</td>
                  <td style="font-family:monospace;color:var(--color-secondary);">${Security.escapeHtml(u.password || '••••••••')}</td>
                  <td>
                    <select onchange="UI.adminChangeRole('${u.id}', this.value)">
                      <option value="user" ${u.role === 'user' ? 'selected' : ''}>Regular User</option>
                      <option value="admin_finance" ${u.role === 'admin_finance' ? 'selected' : ''}>Admin Keuangan</option>
                      <option value="admin_ai" ${u.role === 'admin_ai' ? 'selected' : ''}>Admin AI</option>
                      <option value="super_admin" ${u.role === 'super_admin' ? 'selected' : ''}>Super Admin</option>
                    </select>
                  </td>
                  <td style="text-align:right;white-space:nowrap;">
                    <button type="button" class="btn-xs btn-outline" onclick="UI.adminEditUser('${u.id}')">Edit</button>
                    <button type="button" class="btn-xs btn-outline" onclick="UI.adminResetUserPassword('${u.id}')">Reset PW</button>
                    <button type="button" class="btn-xs btn-outline" onclick="UI.quickSwitchUser('${u.id}')">Masuk</button>
                    ${u.id === me.id ? '' : `<button type="button" class="btn-xs btn-danger" onclick="UI.adminDeleteUser('${u.id}')">Hapus</button>`}
                  </td>
                </tr>
              `).join('')}
            </tbody>
          </table>
        </div>
        <p class="text-xs text-secondary mt-2 m-0">Super Admin terakhir tidak dapat diturunkan role-nya atau dihapus.</p>
      </div>
    `;
  }

  if (tab === 'features' && ctx.isSuper) {
    const f = (ctx.site && ctx.site.featuresEnabled) || {};
    const toggleRow = (id, key, title, desc) => `
      <div class="admin-toggle-row">
        <div>
          <strong class="text-sm">${title}</strong>
          <div class="text-xs text-secondary">${desc}</div>
        </div>
        <label class="admin-switch">
          <input type="checkbox" id="${id}" ${f[key] !== false ? 'checked' : ''} />
          <span></span>
        </label>
      </div>`;

    return `
      <div class="card p-4">
        <h4 class="m-0">🧩 Kontrol Fitur Aplikasi</h4>
        <p class="text-xs text-secondary mt-1 mb-3">Matikan fitur untuk menyembunyikannya dari seluruh pengguna (berlaku seketika).</p>
        ${toggleRow('feat-ai', 'aiCopilot', 'DuoAI Copilot', 'Tombol & panel chatbot AI di seluruh aplikasi.')}
        ${toggleRow('feat-collab', 'collabSpace', 'Collab Space (Kas Bersama)', 'Menu ruang bersama, split bill, dan settle up.')}
        ${toggleRow('feat-s2s', 'safeToSpend', 'Safe-to-Spend', 'Widget kuota belanja aman harian.')}
        ${toggleRow('feat-chips', 'quickChips', 'Saran Cepat Chat', 'Chip pertanyaan cepat di panel DuoAI.')}
        ${toggleRow('feat-export', 'exportReport', 'Ekspor Laporan', 'Menu ekspor laporan keuangan pengguna.')}
        <div class="flex gap-2 mt-4">
          <button type="button" class="btn btn-primary" onclick="UI.adminSaveFeatures()">
            <span class="material-symbols-rounded">save</span> Simpan Pengaturan Fitur
          </button>
        </div>
      </div>
    `;
  }

  if (tab === 'data' && ctx.isSuper) {
    // Preload ringkasan state dari backend SQLite lalu refresh tabel (fallback localStorage)
    if (typeof setTimeout === 'function') {
      setTimeout(() => {
        try {
          const users = (window.DuoAuth ? DuoAuth.getUsers() : ctx.users) || [];
          adminPreloadUserStates(users).then(() => {
            const tbody = document.getElementById('admin-users-data-tbody');
            if (tbody) tbody.innerHTML = adminUserRowsHtml(users);
          }).catch(() => {});
        } catch (e) {}
      }, 0);
    }
    return `
      <div class="card p-4 mb-4">
        <h4 class="m-0">🗂️ Kelola Data Pengguna</h4>
        <p class="text-xs text-secondary mt-1 mb-3">
          Data keuangan tersimpan per akun di browser ini. Super Admin dapat melihat ringkasan, mereset, menghapus transaksi, atau mengekspor data.
        </p>
        <div class="admin-table-wrap">
          <table class="admin-table">
            <thead>
              <tr>
                <th>Pengguna</th>
                <th>Status Data</th>
                <th style="text-align:right;">Saldo Pribadi</th>
                <th style="text-align:right;">Kas Bersama</th>
                <th style="text-align:right;">Transaksi</th>
                <th style="text-align:right;">Aksi</th>
              </tr>
            </thead>
            <tbody id="admin-users-data-tbody">
              ${adminUserRowsHtml(ctx.users)}
            </tbody>
          </table>
        </div>
      </div>

      <div class="card p-4">
        <h4 class="m-0 mb-2">Pratinjau Data</h4>
        <div id="admin-user-data-preview">
          <p class="text-xs text-secondary">Pilih <strong>Lihat</strong> pada salah satu pengguna untuk menampilkan ringkasan transaksi.</p>
        </div>
      </div>
    `;
  }

  return window.renderAdminTabPart2 ? window.renderAdminTabPart2(tab, ctx) : '';
};

window.renderAdminTabPart2 = function (tab, ctx) {
  if (tab === 'finance' && ctx.isFinance) {
    const txs = DuoState.data.transactions || [];
    const income = txs.filter(t => (t.amount || 0) > 0).reduce((s, t) => s + t.amount, 0);
    const expense = txs.filter(t => (t.amount || 0) < 0).reduce((s, t) => s + Math.abs(t.amount), 0);

    return `
      <div class="card p-4 mb-4">
        <div class="flex justify-between items-center flex-wrap gap-2">
          <div>
            <h4 class="m-0">💰 Audit Finansial (Fitur A)</h4>
            <p class="text-xs text-secondary mt-1 m-0">Mutasi rekening pribadi dan split bill bersama.</p>
          </div>
          <button type="button" class="btn-xs btn-primary" onclick="UI.exportAdminPdf()">
            <span class="material-symbols-rounded icon-xs">picture_as_pdf</span> Cetak PDF
          </button>
        </div>
        <div class="stats-grid mt-3">
          <div class="admin-stat">
            <div class="text-xs text-secondary font-semibold">TOTAL PEMASUKAN</div>
            <div class="text-lg font-bold text-emerald mt-1">${formatMoney(income)}</div>
          </div>
          <div class="admin-stat">
            <div class="text-xs text-secondary font-semibold">TOTAL PENGELUARAN</div>
            <div class="text-lg font-bold text-danger mt-1">${formatMoney(expense)}</div>
          </div>
          <div class="admin-stat">
            <div class="text-xs text-secondary font-semibold">SELISIH</div>
            <div class="text-lg font-bold mt-1">${formatMoney(income - expense)}</div>
          </div>
        </div>
      </div>

      <div class="card p-4">
        <h4 class="m-0 mb-2">Riwayat Transaksi</h4>
        <div class="admin-table-wrap">
          <table class="admin-table">
            <thead>
              <tr>
                <th>Tanggal</th>
                <th>Keterangan</th>
                <th>Kategori</th>
                <th>Scope</th>
                <th style="text-align:right;">Nominal</th>
              </tr>
            </thead>
            <tbody>
              ${txs.length ? txs.slice(0, 30).map(tx => `
                <tr>
                  <td style="color:var(--color-secondary);">${Security.escapeHtml(tx.date || tx.displayTime || '')}</td>
                  <td style="font-weight:600;">${Security.escapeHtml(tx.merchant || tx.title || 'Transaksi')}</td>
                  <td>${Security.escapeHtml(tx.category || '-')}</td>
                  <td>
                    <span class="badge ${tx.shared ? 'badge-collab' : 'badge-personal'}">
                      ${tx.shared ? 'Collab Pool' : 'Personal'}
                    </span>
                  </td>
                  <td style="text-align:right;font-weight:700;color:${(tx.amount || 0) < 0 ? '#DC2626' : '#059669'};">
                    ${(tx.amount || 0) < 0 ? '−' : '+'} ${formatMoney(Math.abs(tx.amount || 0))}
                  </td>
                </tr>`).join('') : '<tr><td colspan="5" class="text-center text-secondary" style="padding:16px;">Belum ada transaksi.</td></tr>'}
            </tbody>
          </table>
        </div>
      </div>
    `;
  }

  return window.renderAdminTabPart3 ? window.renderAdminTabPart3(tab, ctx) : '';
};

window.renderAdminTabPart3 = function (tab, ctx) {
  if (tab === 'ai' && ctx.isAiAdmin) {
    const curEndpoint = (localStorage.getItem('duoai_endpoint') || '').replace(/\/+$/, '');
    return `
      <div class="card p-4 mb-4">
        <h4 class="m-0">🤖 Konfigurasi DuoAI Copilot (Fitur B)</h4>
        <p class="text-xs text-secondary mt-1 mb-4">Atur endpoint Ollama/LLM yang dipakai aplikasi.</p>

        <form onsubmit="event.preventDefault(); UI.handleSaveAiConfig();" style="display:grid;gap:12px;">
          <label class="form-group">
            <span>Endpoint AI (kosongkan untuk same-origin via nginx)</span>
            <input type="text" id="admin-ai-endpoint" placeholder="https://contoh-tunnel.trycloudflare.com" value="${Security.escapeHtml(curEndpoint)}" />
            <span class="text-xs text-secondary mt-1">Kosong = memakai proxy <code>/api</code> pada domain yang sama (disarankan saat Docker).</span>
          </label>

          <div class="admin-toggle-row">
            <div>
              <strong class="text-sm">Status Runtime</strong>
              <div class="text-xs text-secondary" id="admin-ai-runtime-sub">${Security.escapeHtml(curEndpoint || 'same-origin (/api via nginx)')}</div>
            </div>
            <strong class="text-sm"><span id="admin-ai-runtime" style="color:var(--secondary);">MEMERIKSA...</span></strong>
          </div>

          <div class="p-3" style="background:rgba(99,102,241,0.06);border:1px solid var(--color-border);border-radius:10px;">
            <div class="text-xs font-semibold text-secondary mb-1">KEBIJAKAN PRIVASI PROMPT</div>
            <p class="text-xs text-secondary m-0">AI dilarang membocorkan saldo/anggaran akun lain. Hanya Super Admin & Admin AI yang boleh mengubah endpoint.</p>
          </div>

          <div class="flex gap-2 flex-wrap">
            <button type="submit" class="btn btn-primary">
              <span class="material-symbols-rounded">cloud_done</span> Simpan Endpoint
            </button>
            <button type="button" class="btn btn-outline" onclick="UI.testAiEndpointConnection()">
              <span class="material-symbols-rounded">wifi</span> Uji Sambungan AI
            </button>
          </div>
        </form>
      </div>

      <div class="card p-4">
        <h4 class="m-0 mb-2">Referensi Cepat</h4>
        <div class="text-xs text-secondary" style="line-height:1.8;">
          <div>• Cek model: <code>docker compose exec ollama ollama list</code></div>
          <div>• Kesehatan RAG: <code>curl -s http://localhost:8080/rag/health</code></div>
          <div>• Endpoint default Docker: kosong (proxy nginx <code>/api</code> → Ollama).</div>
        </div>
      </div>
    `;
  }

  return `<div class="card p-4 text-center text-secondary">Silakan pilih menu tab di atas.</div>`;
};
