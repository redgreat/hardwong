// probe all copper objects within a box. args {cx,cy,r} or {x1,y1,x2,y2}
const tab = await eda.dmt_EditorControl.openDocument('77cc17c5bb230893').catch(() => null);
if (tab) await eda.dmt_EditorControl.waitForDocumentReady(tab);
const A = __CLI__.args || {};
const x1 = A.x1 ?? (A.cx - A.r), x2 = A.x2 ?? (A.cx + A.r);
const y1 = A.y1 ?? (A.cy - A.r), y2 = A.y2 ?? (A.cy + A.r);
const lines = (await eda.pcb_PrimitiveLine.getAll()) || [];
const vias = (await eda.pcb_PrimitiveVia.getAll()) || [];
const pads = (await eda.pcb_PrimitivePad.getAll()) || [];
const inBox = (x, y) => x >= x1 && x <= x2 && y >= y1 && y <= y2;
const out = { lines: [], vias: [], pads: [] };
for (const l of lines) {
  if (inBox(l.startX, l.startY) || inBox(l.endX, l.endY) ||
      (Math.min(l.startX,l.endX) <= x2 && Math.max(l.startX,l.endX) >= x1 && Math.min(l.startY,l.endY) <= y2 && Math.max(l.startY,l.endY) >= y1))
    out.lines.push({ net: l.net, L: l.layer, x1: Math.round(l.startX), y1: Math.round(l.startY), x2: Math.round(l.endX), y2: Math.round(l.endY), w: l.width });
}
for (const v of vias) if (inBox(v.x, v.y)) out.vias.push({ net: v.net, x: Math.round(v.x), y: Math.round(v.y), d: v.diameter || v.d, hole: v.holeDiameter || v.h });
for (const p of pads) if (inBox(p.x, p.y)) {
  const spec = Array.isArray(p.pad) ? p.pad : null;
  out.pads.push({ net: p.net, num: p.padNumber, x: Math.round(p.x), y: Math.round(p.y), L: p.layer, hole: !!p.hole, shape: spec ? spec[0] : '?', size: spec ? spec.slice(1,3) : null });
}
return out;
