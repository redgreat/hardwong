// check whether poured copper (L1) covers given points. args {pts:[[x,y],...]}
const tab = await eda.dmt_EditorControl.openDocument('77cc17c5bb230893').catch(() => null);
if (tab) await eda.dmt_EditorControl.waitForDocumentReady(tab);
const A = __CLI__.args || {};
const pts = A.pts || [[1044,550]];
const poured = (await eda.pcb_PrimitivePoured.getAll().catch(() => [])) || [];
const out = { nPoured: poured.length, layers: [...new Set(poured.map(p => p.layer))] };
// check coverage: point-in-polygon over each poured shape's polygon
function pip(x, y, poly) {
  // poly: flat array with 'L' separators or object
  const vs = [];
  if (typeof poly === 'string') { try { poly = JSON.parse(poly); } catch(e) { return null; } }
  const arr = poly.polygon || poly;
  if (!Array.isArray(arr)) return null;
  let cx = null, cy = null;
  for (const v of arr) {
    if (typeof v !== 'number') continue;
    if (cx === null) cx = v; else { vs.push([cx, v]); cx = null; }
  }
  if (vs.length < 3) return null;
  let inside = false;
  for (let i = 0, j = vs.length - 1; i < vs.length; j = i++) {
    if (((vs[i][1] > y) !== (vs[j][1] > y)) && (x < (vs[j][0] - vs[i][0]) * (y - vs[i][1]) / (vs[j][1] - vs[i][1]) + vs[i][0])) inside = !inside;
  }
  return inside;
}
out.results = [];
for (const [x, y] of pts) {
  const hit = [];
  for (const p of poured) {
    const poly = p.complexPolygon || p.polygon || p.outline;
    for (const key of ['complexPolygon','polygon','outline','filledPolygon']) {
      const v = p[key];
      if (!v) continue;
      const r = pip(x, y, v);
      if (r) hit.push({ layer: p.layer, key });
    }
  }
  out.results.push({ x, y, covered: hit });
}
if (poured[0]) out.sampleKeys = Object.keys(poured[0]).filter(k => typeof poured[0][k] !== 'function');
return out;
