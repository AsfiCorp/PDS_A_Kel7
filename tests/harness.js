// Test harness zero-dependency: memuat state.js/app.js ke dalam VM context
// dengan stub localStorage & DOM minimal. Dipakai oleh semua test UI/UX.
const fs = require('fs');
const path = require('path');
const vm = require('vm');

function makeStorage() {
  const map = new Map();
  return {
    getItem: (k) => (map.has(k) ? map.get(k) : null),
    setItem: (k, v) => { map.set(k, String(v)); },
    removeItem: (k) => { map.delete(k); },
    clear: () => map.clear(),
    _map: map
  };
}

function makeElement() {
  return {
    style: {},
    classList: { add() {}, remove() {}, toggle() {}, contains() { return false; } },
    innerHTML: '',
    textContent: '',
    value: '',
    checked: false,
    disabled: false,
    addEventListener() {},
    focus() {},
    select() {},
    remove() {},
    appendChild() {},
    scrollIntoView() {},
    closest() { return null; },
    querySelector() { return null; },
    querySelectorAll() { return []; },
    setAttribute() {},
    getAttribute() { return null; }
  };
}

function createContext() {
  const storage = makeStorage();
  const cssVars = {};
  const rootClasses = {};
  const document = {
    title: '',
    body: makeElement(),
    documentElement: {
      style: { setProperty(k, v) { cssVars[k] = v; } },
      classList: {
        add(c) { rootClasses[c] = true; },
        remove(c) { rootClasses[c] = false; },
        toggle(c, on) { rootClasses[c] = on === undefined ? !rootClasses[c] : !!on; },
        contains(c) { return !!rootClasses[c]; }
      }
    },
    getElementById: () => null,
    querySelector: () => null,
    querySelectorAll: () => [],
    createElement: () => makeElement(),
    addEventListener() {},
    execCommand() { return true; }
  };

  const ctx = {
    console,
    localStorage: storage,
    sessionStorage: makeStorage(),
    document,
    navigator: { clipboard: null },
    confirm: () => true,
    prompt: () => null,
    alert: () => {},
    setTimeout: () => 0,
    clearTimeout: () => {},
    URL: { createObjectURL: () => 'blob:test', revokeObjectURL: () => {} },
    Blob: function Blob() {},
    fetch: async () => ({ ok: false, status: 0, json: async () => ({}) }),
    AbortController: class { constructor() { this.signal = {}; } abort() {} },
    addEventListener() {},
    __cssVars: cssVars,
    __rootClasses: rootClasses
  };

  ctx.window = ctx;
  vm.createContext(ctx);

  const load = (file) => {
    const full = path.join(__dirname, '..', 'websitekeuangan-v2', file);
    vm.runInContext(fs.readFileSync(full, 'utf8'), ctx, { filename: file });
  };

  load('state.js');

  return { ctx, load, storage };
}

module.exports = { createContext, makeStorage, makeElement };
