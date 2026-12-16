const tab = await eda.dmt_EditorControl.openDocument('77cc17c5bb230893').catch(() => null);
if (tab) await eda.dmt_EditorControl.waitForDocumentReady(tab);
const A = (typeof __CLI__ !== 'undefined' && __CLI__.args) || {};
const CLEAR = A.clearance ?? 8;
const BOARD = { w: 2650, h: 2100 };
const BODY = {
  U1: [654, 520], U2: [697, 622], U3: [398, 382], U12: [484, 396],
  ANT1: [126, 63], ANT2: [1953, 315], BT1: [300, 240], BT2: [189, 189],
  J1: [352, 287], U7: [157, 157], U8: [118, 79], L1: [157, 157], L2: [157, 157],
};
function rot90ish(rot) {
  const r = ((Math.round(rot || 0) % 180) + 180) % 180;
  return r === 90;
}
function inflate(b, d) { return [b[0] - d, b[1] - d, b[2] + d, b[3] + d]; }
function overlap(a, b) { return a[0] < b[2] && b[0] < a[2] && a[1] < b[3] && b[1] < a[3]; }
function areaInter(a, b) {
  const x = Math.max(0, Math.min(a[2], b[2]) - Math.max(a[0], b[0]));
  const y = Math.max(0, Math.min(a[3], b[3]) - Math.max(a[1], b[1]));
  return +(x * y).toFixed(1);
}
const comps = (await eda.pcb_PrimitiveComponent.getAll()) || [];
const items = [];
for (const c of comps) {
  const pins = await eda.pcb_PrimitiveComponent.getAllPinsByPrimitiveId(c.primitiveId);
  let x0 = Infinity, y0 = Infinity, x1 = -Infinity, y1 = -Infinity;
  for (const p of pins || []) {
    let w = Number(p.pad?.[1]) || 30, h = Number(p.pad?.[2]) || 30;
    if (rot90ish(p.rotation)) [w, h] = [h, w];
    x0 = Math.min(x0, p.x - w / 2); x1 = Math.max(x1, p.x + w / 2);
    y0 = Math.min(y0, p.y - h / 2); y1 = Math.max(y1, p.y + h / 2);
  }
  const body = BODY[c.designator];
  if (body) {
    let [bw, bh] = body;
    if (rot90ish(c.rotation)) [bw, bh] = [bh, bw];
    x0 = Math.min(x0, c.x - bw / 2); x1 = Math.max(x1, c.x + bw / 2);
    y0 = Math.min(y0, c.y - bh / 2); y1 = Math.max(y1, c.y + bh / 2);
  }
  if (!Number.isFinite(x0)) continue;
  items.push({ ref: c.designator, layer: c.layer, x: c.x, y: c.y, box: [x0, y0, x1, y1], inflated: inflate([x0, y0, x1, y1], CLEAR) });
}
const collisions = [];
for (let i = 0; i < items.length; i++) for (let j = i + 1; j < items.length; j++) {
  const a = items[i], b = items[j];
  if (a.layer !== b.layer) continue;
  if (overlap(a.inflated, b.inflated)) collisions.push({ a: a.ref, b: b.ref, layer: a.layer, overlapMil2: areaInter(a.inflated, b.inflated), aBox: a.box.map(v => +v.toFixed(1)), bBox: b.box.map(v => +v.toFixed(1)) });
}
const edge = [];
for (const it of items) {
  const b = it.box;
  const problems = [];
  if (b[0] < 0) problems.push('xmin=' + (+b[0].toFixed(1)));
  if (b[1] < 0) problems.push('ymin=' + (+b[1].toFixed(1)));
  if (b[2] > BOARD.w) problems.push('xmax=' + (+b[2].toFixed(1)));
  if (b[3] > BOARD.h) problems.push('ymax=' + (+b[3].toFixed(1)));
  if (problems.length) edge.push({ ref: it.ref, layer: it.layer, problems });
}
return {
  clearance: CLEAR,
  count: items.length,
  collisionCount: collisions.length,
  collisions: collisions.sort((a, b) => b.overlapMil2 - a.overlapMil2),
  edge,
  boxes: items.map(x => ({ ref: x.ref, layer: x.layer, x: x.x, y: x.y, box: x.box.map(v => +v.toFixed(1)) })),
};
