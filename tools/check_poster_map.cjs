// Static/offline contract for the poster map; no dependencies or file writes.
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');
const root = path.resolve(__dirname, '..');
const mapRoot = path.join(root, 'mappa_poster');
const read = p => fs.readFileSync(path.join(root, p), 'utf8');
const context = vm.createContext({});
vm.runInContext(read('mappa_poster/content.js') + '\nglobalThis.data = VIEWS;', context);
const views = context.data;
assert.deepEqual(Object.keys(views).sort(), ['history', 'method', 'results']);
assert.equal(views.history.nodes.length, 10);
assert.equal(views.results.nodes.length, 5);
const interactive = ['cloud', 'd2', 'memory', 'distance', 'correction', 'update'];
for (const id of interactive) assert(views.method.nodes.some(n => n.id === id));
const ids = new Set();
let sources = 0, figures = 0;
for (const view of Object.values(views)) {
  for (const n of view.nodes) {
    assert(!ids.has(n.id), `Duplicate concept ${n.id}`);
    ids.add(n.id);
    for (const field of ['title', 'text', 'limit', 'source']) {
      assert.equal(typeof n[field], 'string', `${n.id}: ${field}`);
      assert(n[field].trim(), `${n.id}: empty ${field}`);
    }
    const source = path.resolve(root, n.source.split('#')[0]);
    assert(source.startsWith(root + path.sep) && fs.statSync(source).isFile(), n.source);
    sources++;
    if (n.image) {
      const figure = path.resolve(root, 'assets/readme', n.image);
      assert(figure.startsWith(path.join(root, 'assets/readme') + path.sep));
      assert(fs.statSync(figure).isFile(), n.image);
      figures++;
    }
  }
}
const html = read('mappa_poster/index.html');
for (const [, target] of html.matchAll(/(?:src|href)="([^"#]+)"/g)) {
  if (/^https?:/.test(target)) continue;
  const resolved = path.resolve(mapRoot, target.split('#')[0]);
  assert(resolved.startsWith(root + path.sep) && fs.statSync(resolved).isFile(), target);
}
const app = read('mappa_poster/app.js');
assert(app.includes('src="../assets/readme/${n.image}"'), 'Shared figure path');
assert(!html.includes('Local review draft'), 'Remove draft-only publication status');
assert(html.includes('../mappa_interattiva/index.html'), 'Historical map remains reachable');
function csv(name) {
  const [header, ...rows] = read('results/final/tables/' + name).trim().split(/\r?\n/).map(s => s.split(','));
  return rows.map(row => Object.fromEntries(header.map((h, i) => [h, row[i]])));
}
const ranking = views.results.nodes.find(n => n.id === 'r2');
for (const row of csv('reidentification_test.csv')) {
  const count = Math.round(Number(row.detections) * Number(row.top1_percent) / 100);
  assert(ranking.extra.includes(`${count}/${row.detections} = ${Number(row.top1_percent).toFixed(1)}%`), row.memory);
  assert(ranking.extra.includes(`${Number(row.ci95_low_percent).toFixed(1)}–${Number(row.ci95_high_percent).toFixed(1)}%`), row.memory + ' CI');
  assert.equal(Number(row.segments), 31);
}
const tracking = views.results.nodes.find(n => n.id === 'r4');
for (const row of csv('tracking_test.csv')) {
  assert(tracking.extra.includes(`<td>${Number(row.idf1_percent).toFixed(2)}%</td><td>${Number(row.mpcl_percent).toFixed(2)}%</td>`), row.method);
}
console.log(`Poster map checks passed: 21 interactive concepts, ${sources} source links, ${figures} figure references; canonical ranking/CI/tracking tables, static assets and historical-map link. No writes.`);
