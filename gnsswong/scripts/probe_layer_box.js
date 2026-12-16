// objects on ONE layer in box. args {L, x1,y1,x2,y2}
const tab = await eda.dmt_EditorControl.openDocument('77cc17c5bb230893').catch(() => null);
if (tab) await eda.dmt_EditorControl.waitForDocumentReady(tab);
const A = __CLI__.args || {};
const lines = (await eda.pcb_PrimitiveLine.getAll()) || [];
const out = [];
for (const l of lines) {
  if (l.layer !== A.L) continue;
  if (Math.min(l.startX,l.endX) <= A.x2 && Math.max(l.startX,l.endX) >= A.x1 && Math.min(l.startY,l.endY) <= A.y2 && Math.max(l.startY,l.endY) >= A.y1)
    out.push({ net: l.net, x1: +l.startX.toFixed(1), y1: +l.startY.toFixed(1), x2: +l.endX.toFixed(1), y2: +l.endY.toFixed(1), w: l.width });
}
return out;
