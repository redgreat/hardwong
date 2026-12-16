// collision check for proposed objects against current board state.
// args: {lines:[{net,L,x1,y1,x2,y2,w}], vias:[{net,x,y,d,h}], clr?:clearance(default 6)}
// returns list of collisions with descriptions. pads expanded per their real rect/polygon shape.
const tab = await eda.dmt_EditorControl.openDocument('77cc17c5bb230893').catch(() => null);
if (tab) await eda.dmt_EditorControl.waitForDocumentReady(tab);
const A = __CLI__.args || {};
const CLR = A.clr ?? 6;
const lines = (await eda.pcb_PrimitiveLine.getAll()) || [];
const vias = (await eda.pcb_PrimitiveVia.getAll()) || [];
const pads = (await eda.pcb_PrimitivePad.getAll()) || [];

function segDist(ax, ay, bx, by, cx, cy) {
  const dx = bx - ax, dy = by - ay, L2 = dx * dx + dy * dy;
  let t = L2 ? ((cx - ax) * dx + (cy - ay) * dy) / L2 : 0;
  t = Math.max(0, Math.min(1, t));
  return Math.hypot(ax + t * dx - cx, ay + t * dy - cy);
}
function segSeg(ax, ay, bx, by, cx, cy, dx, dy) {
  return Math.min(segDist(ax, ay, bx, by, cx, cy), segDist(ax, ay, bx, by, dx, dy), segDist(cx, cy, dx, dy, ax, ay), segDist(cx, cy, dx, dy, bx, by));
}
// pad shapes as point lists for distance testing: center + corners
function padPts(p) {
  const spec = Array.isArray(p.pad) ? p.pad : null;
  let w = 20, h = 20;
  if (spec && spec[0] === 'RECT') { w = spec[1]; h = spec[2]; }
  if (spec && spec[0] === 'ELLIPSE') { w = spec[1]; h = spec[2] || spec[1]; }
  if (spec && spec[0] === 'POLYGON' && Array.isArray(spec[1])) {
    // polygon: use vertices
    const pts = []; let cx = null;
    for (const v of spec[1]) { if (typeof v !== 'number') continue; if (cx === null) cx = v; else { pts.push([cx, v]); cx = null; } }
    return { poly: pts, x: p.x, y: p.y };
  }
  const rot = p.rotation || 0;
  if (Math.abs(Math.abs(rot) - 90) < 1 || Math.abs(Math.abs(rot) - 270) < 1) [w, h] = [h, w];
  return { x: p.x, y: p.y, w: w / 2, h: h / 2 };
}
function distToPad(px, py, pad) {
  if (pad.poly) {
    let d = 1e9;
    const vs = pad.poly;
    for (let i = 0; i < vs.length; i++) {
      const a = vs[i], b = vs[(i + 1) % vs.length];
      d = Math.min(d, segDist(a[0], a[1], b[0], b[1], px, py));
    }
    return d; // approx: ignores inside-poly negative
  }
  const dx = Math.max(0, Math.abs(px - pad.x) - pad.w);
  const dy = Math.max(0, Math.abs(py - pad.y) - pad.h);
  return Math.hypot(dx, dy);
}
function inPad(px, py, pad) {
  if (pad.poly) {
    // point-in-polygon
    const vs = pad.poly; let ins = false;
    for (let i = 0, j = vs.length - 1; i < vs.length; j = i++) {
      if ((vs[i][1] > py) !== (vs[j][1] > py) && px < (vs[j][0] - vs[i][0]) * (py - vs[i][1]) / (vs[j][1] - vs[i][1]) + vs[i][0]) ins = !ins;
    }
    return ins;
  }
  return Math.abs(px - pad.x) <= pad.w && Math.abs(py - pad.y) <= pad.h;
}
const padCache = pads.map(p => ({ p, shape: padPts(p), net: p.net, L: p.layer, hole: !!p.hole }));

const collisions = [];
function report(type, mine, net, other) {
  collisions.push({ type, mine, net, other });
}
// check a segment: sample points along it for pad/via proximity; track-track exact
function checkLine(spec) {
  const halfW = (spec.w ?? 10) / 2;
  const len = Math.hypot(spec.x2 - spec.x1, spec.y2 - spec.y1);
  const steps = Math.max(2, Math.ceil(len / 4));
  // vs tracks on same layer
  for (const l of lines) {
    if (l.net === spec.net || l.layer !== spec.L) continue;
    const d = segSeg(spec.x1, spec.y1, spec.x2, spec.y2, l.startX, l.startY, l.endX, l.endY);
    const need = halfW + (l.width ?? 10) / 2 + CLR;
    if (d < need - 0.01) report('track', `L${spec.L} ${spec.x1},${spec.y1}-${spec.x2},${spec.y2}`, spec.net, `${l.net} track@(${l.startX.toFixed(0)},${l.startY.toFixed(0)})-(${l.endX.toFixed(0)},${l.endY.toFixed(0)}) d=${d.toFixed(1)} need${need.toFixed(1)}`);
  }
  // vs vias (all layers for the via barrel; but only same-layer copper matters for line) - approximate: check on same layer lines only; still flag proximity
  for (let i = 0; i <= steps; i++) {
    const px = spec.x1 + (spec.x2 - spec.x1) * i / steps;
    const py = spec.y1 + (spec.y2 - spec.y1) * i / steps;
    for (const v of vias) {
      if (v.net === spec.net) continue;
      const d = Math.hypot(px - v.x, py - v.y);
      const need = halfW + (v.diameter ?? v.d ?? 24) / 2 + CLR;
      if (d < need - 0.01) { report('via', `L${spec.L} seg@${px.toFixed(0)},${py.toFixed(0)}`, spec.net, `${v.net} via@(${v.x},${v.y}) d=${d.toFixed(1)}`); break; }
    }
    for (const pc of padCache) {
      if (pc.net === spec.net) continue;
      if (!pc.hole && pc.L !== spec.L) continue; // smd pad only matters on its own layer
      const d = distToPad(px, py, pc.shape);
      const need = halfW + CLR;
      if (d < need - 0.01 || inPad(px, py, pc.shape)) { report('pad', `L${spec.L} seg@${px.toFixed(0)},${py.toFixed(0)}`, spec.net, `${pc.net} pad@(${pc.shape.x},${pc.shape.y})`); break; }
    }
  }
}
function checkVia(spec) {
  const r = (spec.d ?? 24) / 2;
  for (const l of lines) {
    if (l.net === spec.net) continue;
    const d = segDist(l.startX, l.startY, l.endX, l.endY, spec.x, spec.y);
    const need = r + (l.width ?? 10) / 2 + CLR;
    if (d < need - 0.01) report('via-track', `via@${spec.x},${spec.y}`, spec.net, `${l.net} L${l.layer} (${l.startX.toFixed(0)},${l.startY.toFixed(0)})-(${l.endX.toFixed(0)},${l.endY.toFixed(0)}) d=${d.toFixed(1)}`);
  }
  for (const v of vias) {
    if (v.net === spec.net) continue;
    const d = Math.hypot(spec.x - v.x, spec.y - v.y);
    const need = r + (v.diameter ?? 24) / 2 + CLR;
    if (d < need - 0.01) report('via-via', `via@${spec.x},${spec.y}`, spec.net, `${v.net} via@(${v.x},${v.y}) d=${d.toFixed(1)}`);
  }
  for (const pc of padCache) {
    if (pc.net === spec.net) continue;
    const d = distToPad(spec.x, spec.y, pc.shape);
    const need = r + CLR;
    if (d < need - 0.01 || inPad(spec.x, spec.y, pc.shape)) report('via-pad', `via@${spec.x},${spec.y}`, spec.net, `${pc.net} pad@(${pc.shape.x},${pc.shape.y}) d=${d.toFixed(1)}`);
  }
}
for (const l of A.lines || []) checkLine(l);
for (const v of A.vias || []) checkVia(v);
return { collisions, n: collisions.length };
