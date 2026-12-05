const tab = await eda.dmt_EditorControl.openDocument('77cc17c5bb230893').catch(() => null);
if (tab) await eda.dmt_EditorControl.waitForDocumentReady(tab);
const out = {};
const lines = await eda.pcb_PrimitiveLine.getAll();
// segments passing within 30mil of the via center (1059,808) on L2 or L15
const segNear = (l, cx, cy) => {
  const dx = l.endX - l.startX, dy = l.endY - l.startY;
  const len2 = dx * dx + dy * dy;
  let t = len2 ? ((cx - l.startX) * dx + (cy - l.startY) * dy) / len2 : 0;
  t = Math.max(0, Math.min(1, t));
  const px = l.startX + t * dx, py = l.startY + t * dy;
  return Math.hypot(px - cx, py - cy) < 30;
};
const del = (lines || []).filter(l => (l.layer === 2 || l.layer === 15) && segNear(l, 1059, 808));
out.del = del.map(l => `${l.net} L${l.layer} ${Math.round(l.startX)},${Math.round(l.startY)}->${Math.round(l.endX)},${Math.round(l.endY)}`);
if (del.length) await eda.pcb_PrimitiveLine.delete(del.map(l => l.primitiveId));
try { await eda.pcb_PrimitivePour.rebuildAllCopperRegions(); } catch (e) {}
await eda.pcb_Document.save();
return out;
