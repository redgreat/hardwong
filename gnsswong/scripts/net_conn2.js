// geometric connectivity analysis for given nets: args {nets:[...]}
const tab = await eda.dmt_EditorControl.openDocument('77cc17c5bb230893').catch(() => null);
if (tab) await eda.dmt_EditorControl.waitForDocumentReady(tab);
const A = __CLI__.args || {};
const want = new Set(A.nets || []);
const lines = (await eda.pcb_PrimitiveLine.getAll()) || [];
const vias = (await eda.pcb_PrimitiveVia.getAll()) || [];
const pads = (await eda.pcb_PrimitivePad.getAll()) || [];

// union-find over geometric objects per net
function analyze(net) {
  const objs = [];
  for (const l of lines) if (l.net === net) objs.push({ t: 'line', L: l.layer, x1: l.startX, y1: l.startY, x2: l.endX, y2: l.endY, w: (l.width || 10) / 2 });
  for (const v of vias) if (v.net === net) objs.push({ t: 'via', x: v.x, y: v.y, r: (v.diameter || v.d || 24) / 2 });
  const netPads = [];
  for (const p of pads) if (p.net === net) {
    const spec = Array.isArray(p.pad) ? p.pad : null;
    let w = 20, h = 20;
    if (spec && spec[0] === 'RECT') { w = spec[1]; h = spec[2]; }
    if (spec && spec[0] === 'ELLIPSE') { w = spec[1]; h = spec[2] || spec[1]; }
    const rot = p.rotation || 0;
    if (Math.abs(Math.abs(rot) - 90) < 1 || Math.abs(Math.abs(rot) - 270) < 1) [w, h] = [h, w];
    netPads.push({ t: 'pad', x: p.x, y: p.y, w: w / 2, h: h / 2, L: p.layer, num: p.padNumber, hole: !!p.hole });
  }
  objs.push(...netPads);
  // touch test: lines touch if share endpoint within 1.5 or cross; via touches line if within r+linehalf of any line point(segment approx by endpoints+mid)
  const n = objs.length;
  const parent = [...Array(n).keys()];
  const find = x => { while (parent[x] !== x) { parent[x] = parent[parent[x]]; x = parent[x]; } return x; };
  const uni = (a, b) => { parent[find(a)] = find(b); };
  const pts = o => o.t === 'line' ? [[o.x1, o.y1], [(o.x1 + o.x2) / 2, (o.y1 + o.y2) / 2], [o.x2, o.y2]] : [[o.x, o.y]];
  function touch(a, b) {
    // layer compatibility: via/holed pad touches all layers; line touches same layer only (or via)
    const layerOf = o => o.t === 'line' ? o.L : (o.t === 'pad' && !o.hole ? o.L : -1);
    const la = layerOf(a), lb = layerOf(b);
    if (la !== -1 && lb !== -1 && la !== lb) return false;
    if (la !== -1 && lb !== -1 && la === lb) { }
    for (const [ax, ay] of pts(a)) for (const [bx, by] of pts(b)) {
      const ra = a.t === 'via' ? a.r : a.t === 'pad' ? Math.max(a.w, a.h) : (a.w || 5) + 1.5;
      const rb = b.t === 'via' ? b.r : b.t === 'pad' ? Math.max(b.w, b.h) : (b.w || 5) + 1.5;
      if (Math.hypot(ax - bx, ay - by) <= (ra + rb) / 2 + 2) return true;
    }
    return false;
  }
  for (let i = 0; i < n; i++) for (let j = i + 1; j < n; j++) if (touch(objs[i], objs[j])) uni(i, j);
  const groups = {};
  objs.forEach((o, i) => { const r = find(i); (groups[r] = groups[r] || []).push(o); });
  return {
    net, objs: n,
    groups: Object.values(groups).map(g => ({
      size: g.length,
      pads: g.filter(o => o.t === 'pad').map(o => `(${o.x},${o.y})`),
      span: g.filter(o => o.t !== 'pad').length,
    })),
    padTotal: netPads.length,
  };
}
const out = [];
for (const net of want) out.push(analyze(net));
return out;
