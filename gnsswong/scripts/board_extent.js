const tab = await eda.dmt_EditorControl.openDocument('77cc17c5bb230893').catch(() => null);
if (tab) await eda.dmt_EditorControl.waitForDocumentReady(tab);
const out = {};
// board outline: try document/frame APIs
try {
  const f = await eda.pcb_Document.getBoardOutline?.() ?? null;
  out.outline = f;
} catch (e) {}
// fallback: measure extents of all objects
const lines = (await eda.pcb_PrimitiveLine.getAll()) || [];
let minX = 1e9, maxX = -1e9, minY = 1e9, maxY = -1e9;
for (const l of lines) {
  minX = Math.min(minX, l.startX, l.endX); maxX = Math.max(maxX, l.startX, l.endX);
  minY = Math.min(minY, l.startY, l.endY); maxY = Math.max(maxY, l.startY, l.endY);
}
out.copperExtent = { minX, maxX, minY, maxY, w: maxX - minX, h: maxY - minY };
// mounting holes: find TH pads/holes near corners with large diameter
const vias = (await eda.pcb_PrimitiveVia.getAll()) || [];
// pours extent
const pours = (await eda.pcb_PrimitivePour.getAll().catch(() => [])) || [];
out.pourCount = pours.length;
if (pours[0]) {
  const keys = Object.keys(pours[0]).filter(k => typeof pours[0][k] !== 'function');
  out.pourKeys = keys.slice(0, 20);
}
return out;
