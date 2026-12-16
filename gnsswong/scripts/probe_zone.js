// probe everything within radius of a point: args {x,y,r}
const tab = await eda.dmt_EditorControl.openDocument('77cc17c5bb230893').catch(() => null);
if (tab) await eda.dmt_EditorControl.waitForDocumentReady(tab);
const A = __CLI__.args || {};
const R = A.r ?? 80;
const cx = A.x, cy = A.y;
const near = (x, y) => Math.abs(x - cx) <= R && Math.abs(y - cy) <= R;
const out = { pads: [], lines: [], vias: [] };
for (const p of (await eda.pcb_PrimitivePad.getAll()) || []) {
  if (near(p.x, p.y)) out.pads.push({ net: p.net, num: p.padNumber, x: p.x, y: p.y, pad: p.pad, L: p.layer, rot: p.rotation });
}
for (const l of (await eda.pcb_PrimitiveLine.getAll()) || []) {
  const mx = (l.startX + l.endX) / 2, my = (l.startY + l.endY) / 2;
  if (near(mx, my) || near(l.startX, l.startY) || near(l.endX, l.endY))
    out.lines.push({ net: l.net, L: l.layer, x1: +l.startX.toFixed(1), y1: +l.startY.toFixed(1), x2: +l.endX.toFixed(1), y2: +l.endY.toFixed(1), w: l.width });
}
for (const v of (await eda.pcb_PrimitiveVia.getAll()) || []) {
  if (near(v.x, v.y)) out.vias.push({ net: v.net, x: v.x, y: v.y });
}
return out;
