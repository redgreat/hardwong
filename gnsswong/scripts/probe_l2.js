const tab = await eda.dmt_EditorControl.openDocument('77cc17c5bb230893').catch(() => null);
if (tab) await eda.dmt_EditorControl.waitForDocumentReady(tab);
const A = __CLI__.args || {};
const x1=A.x1,y1=A.y1,x2=A.x2,y2=A.y2;
const lines = (await eda.pcb_PrimitiveLine.getAll()) || [];
const vias = (await eda.pcb_PrimitiveVia.getAll()) || [];
const out = { lines: [], vias: [] };
for (const l of lines) {
  if (l.layer !== 2 && l.layer !== 12) continue;
  if (Math.min(l.startX,l.endX) <= x2 && Math.max(l.startX,l.endX) >= x1 && Math.min(l.startY,l.endY) <= y2 && Math.max(l.startY,l.endY) >= y1)
    out.lines.push({ net: l.net, x1: Math.round(l.startX), y1: Math.round(l.startY), x2: Math.round(l.endX), y2: Math.round(l.endY), w: l.width });
}
for (const v of vias) if (v.x>=x1&&v.x<=x2&&v.y>=y1&&v.y<=y2) out.vias.push({ net: v.net, x: Math.round(v.x), y: Math.round(v.y) });
return out;
