// full-board connectivity status: every net's pad groups
const tab = await eda.dmt_EditorControl.openDocument('77cc17c5bb230893').catch(() => null);
if (tab) await eda.dmt_EditorControl.waitForDocumentReady(tab);
const lines = (await eda.pcb_PrimitiveLine.getAll()) || [];
const vias = (await eda.pcb_PrimitiveVia.getAll()) || [];
const pads = (await eda.pcb_PrimitivePad.getAll()) || [];

const nets = [...new Set(pads.map(p => p.net).filter(Boolean))];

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
  const n = objs.length;
  const parent = [...Array(n).keys()];
  const find = x => { while (parent[x] !== x) { parent[x] = parent[parent[x]]; x = parent[x]; } return x; };
  const uni = (a, b) => { parent[find(a)] = find(b); };
  const pts = o => o.t === 'line' ? [[o.x1, o.y1], [(o.x1 + o.x2) / 2, (o.y1 + o.y2) / 2], [o.x2, o.y2]] : [[o.x, o.y]];
  function touch(a, b) {
    const layerOf = o => o.t === 'line' ? o.L : (o.t === 'pad' && !o.hole ? o.L : -1);
    const la = layerOf(a), lb = layerOf(b);
    if (la !== -1 && lb !== -1 && la !== lb) return false;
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
  const g = Object.values(groups);
  return {
    net, pads: netPads.length, objs: n,
    groups: g.length,
    padGroups: g.filter(x => x.some(o => o.t === 'pad')).length,
    broken: g.filter(x => x.some(o => o.t === 'pad')).length > 1,
    detail: g.map(x => x.filter(o => o.t === 'pad').map(o => `(${Math.round(o.x)},${Math.round(o.y)})`).join(' ')).filter(s => s),
  };
}

const out = nets.map(analyze);
const broken = out.filter(r => r.broken);
return {
  totalNets: nets.length,
  connected: out.length - broken.length,
  brokenNets: broken.length,
  broken: broken.map(r => ({ net: r.net, pads: r.pads, padGroups: r.padGroups, groups: r.detail })),
};
