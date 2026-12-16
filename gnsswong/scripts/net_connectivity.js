// Geometric connectivity audit for critical nets.
// Builds per-net graph: pads + line segments + vias, edges where geometry intersects.
// Reports connected components and whether all pads of the net are in one component.
const tab = await eda.dmt_EditorControl.openDocument('77cc17c5bb230893').catch(() => null);
if (tab) await eda.dmt_EditorControl.waitForDocumentReady(tab);
const A = (typeof __CLI__ !== 'undefined' && __CLI__.args) || {};
const NETS = A.nets || ['GNSS_RF', 'GNSS_RF_ANT', 'ANT4G', 'ANT4G_ANT'];

const lines = (await eda.pcb_PrimitiveLine.getAll()) || [];
const vias = (await eda.pcb_PrimitiveVia.getAll()) || [];
const comps = (await eda.pcb_PrimitiveComponent.getAll()) || [];

// gather pads per net with positions
const padsByNet = {};
for (const c of comps) {
  const des = c.getState_Designator ? c.getState_Designator() : c.designator;
  const id = c.getState_PrimitiveId ? c.getState_PrimitiveId() : c.primitiveId;
  const pins = await eda.pcb_PrimitiveComponent.getAllPinsByPrimitiveId(id);
  for (const p of pins || []) {
    if (!p.net) continue;
    (padsByNet[p.net] = padsByNet[p.net] || []).push({
      ref: des, x: p.x, y: p.y,
      w: p.pad ? Number(p.pad[1]) || 20 : 20, h: p.pad ? Number(p.pad[2]) || 20 : 20,
    });
  }
}
// also multi-layer pads primitive (through hole)
const thPads = (await eda.pcb_PrimitivePad.getAll()) || [];
for (const p of thPads) {
  const net = p.getState_NetName ? p.getState_NetName() : p.net;
  if (!net) continue;
  (padsByNet[net] = padsByNet[net] || []).push({
    ref: 'TH', x: p.getState_X ? p.getState_X() : p.x, y: p.getState_Y ? p.getState_Y() : p.y,
    w: 30, h: 30,
  });
}

function segDist(x1, y1, x2, y2, px, py) {
  const dx = x2 - x1, dy = y2 - y1;
  const l2 = dx * dx + dy * dy;
  let t = l2 ? ((px - x1) * dx + (py - y1) * dy) / l2 : 0;
  t = Math.max(0, Math.min(1, t));
  return Math.hypot(px - (x1 + t * dx), py - (y1 + t * dy));
}
function segsIntersect(a, b) {
  // coarse: sample distance endpoints to segment
  const d1 = segDist(a.x1, a.y1, a.x2, a.y2, b.x1, b.y1);
  const d2 = segDist(a.x1, a.y1, a.x2, a.y2, b.x2, b.y2);
  const d3 = segDist(b.x1, b.y1, b.x2, b.y2, a.x1, a.y1);
  const d4 = segDist(b.x1, b.y1, b.x2, b.y2, a.x2, a.y2);
  return Math.min(d1, d2, d3, d4);
}

const out = {};
for (const net of NETS) {
  const nl = lines.filter(l => (l.getState_NetName ? l.getState_NetName() : l.net) === net)
    .map(l => ({
      x1: l.getState_StartX ? l.getState_StartX() : l.startX, y1: l.getState_StartY ? l.getState_StartY() : l.startY,
      x2: l.getState_EndX ? l.getState_EndX() : l.endX, y2: l.getState_EndY ? l.getState_EndY() : l.endY,
      w: l.getState_LineWidth ? l.getState_LineWidth() : l.lineWidth || 10,
      layer: l.getState_Layer ? l.getState_Layer() : l.layer,
    }));
  const np = (padsByNet[net] || []).map(p => ({ ...p }));
  // nodes: lines 0..n-1, pads n..n+m-1
  const nL = nl.length, nP = np.length;
  const parent = Array.from({ length: nL + nP }, (_, i) => i);
  const find = i => { while (parent[i] !== i) { parent[i] = parent[parent[i]]; i = parent[i]; } return i; };
  const union = (a, b) => { parent[find(a)] = find(b); };
  // line-line joins (endpoint proximity or intersection within width)
  for (let i = 0; i < nL; i++) for (let j = i + 1; j < nL; j++) {
    const tol = (nl[i].w + nl[j].w) / 2 + 2;
    if (segsIntersect(nl[i], nl[j]) <= tol) union(i, j);
  }
  // pad-line joins: pad center within pad-halfsize+linewidth/2 of segment
  for (let p = 0; p < nP; p++) {
    const pad = np[p];
    for (let i = 0; i < nL; i++) {
      const l = nl[i];
      const d = segsIntersect(l, { x1: pad.x, y1: pad.y, x2: pad.x, y2: pad.y, w: 0 });
      const tol = Math.max(pad.w, pad.h) / 2 + l.w / 2 + 1;
      if (d <= tol) union(nL + p, i);
    }
  }
  // group pads
  const groups = {};
  for (let p = 0; p < nP; p++) {
    const g = find(nL + p);
    (groups[g] = groups[g] || []).push(padLabel(np[p]));
  }
  function padLabel(p) { return `${p.ref}(${Math.round(p.x)},${Math.round(p.y)})`; }
  const connectedPads = Object.values(groups).filter(g => g.length > 1);
  const totalLen = nl.reduce((s, l) => s + Math.hypot(l.x2 - l.x1, l.y2 - l.y1), 0);
  out[net] = {
    pads: nP, lines: nL, totalLenMil: +totalLen.toFixed(1),
    padGroups: Object.values(groups), fullyConnected: Object.keys(groups).length <= 1 && nP > 0,
    layers: [...new Set(nl.map(l => l.layer))],
  };
}
return out;
