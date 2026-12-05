const tab = await eda.dmt_EditorControl.openDocument('77cc17c5bb230893').catch(() => null);
if (tab) await eda.dmt_EditorControl.waitForDocumentReady(tab);
const out = {};
const lines = await eda.pcb_PrimitiveLine.getAll();
// find tracks crossing under the pad zone around (1059,808)
const hits = (lines || []).filter(l => {
  const x1 = l.startX, y1 = l.startY, x2 = l.endX, y2 = l.endY;
  const midX = (x1 + x2) / 2, midY = (y1 + y2) / 2;
  return (l.layer === 2 || l.layer === 15) && Math.abs(midX - 1059) < 40 && Math.abs(midY - 808) < 40;
}).map(l => ({ id: l.primitiveId, net: l.net, layer: l.layer, x1: l.startX, y1: l.startY, x2: l.endX, y2: l.endY, w: l.lineWidth }));
out.hits = hits;
return out;
