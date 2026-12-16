// all objects of given nets in a box. args {nets:[...], x1,y1,x2,y2}
const tab = await eda.dmt_EditorControl.openDocument('77cc17c5bb230893').catch(() => null);
if (tab) await eda.dmt_EditorControl.waitForDocumentReady(tab);
const A = __CLI__.args || {};
const nets = new Set(A.nets);
const lines = (await eda.pcb_PrimitiveLine.getAll()) || [];
const vias = (await eda.pcb_PrimitiveVia.getAll()) || [];
const out = [];
for (const l of lines) if (nets.has(l.net)) {
  if (!A.x1 || (Math.min(l.startX,l.endX) <= A.x2 && Math.max(l.startX,l.endX) >= A.x1 && Math.min(l.startY,l.endY) <= A.y2 && Math.max(l.startY,l.endY) >= A.y1))
    out.push({ k:'ln', net: l.net, L: l.layer, x1: +l.startX.toFixed(1), y1: +l.startY.toFixed(1), x2: +l.endX.toFixed(1), y2: +l.endY.toFixed(1), w: l.width });
}
for (const v of vias) if (nets.has(v.net)) {
  if (!A.x1 || (v.x>=A.x1&&v.x<=A.x2&&v.y>=A.y1&&v.y<=A.y2))
    out.push({ k:'via', net: v.net, x: +v.x.toFixed(1), y: +v.y.toFixed(1), d: v.diameter||v.d });
}
return out;
