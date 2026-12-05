const tab = await eda.dmt_EditorControl.openDocument('77cc17c5bb230893').catch(() => null);
if (tab) await eda.dmt_EditorControl.waitForDocumentReady(tab);
const out = {};
// pad at (1059,808): owner + net
const comps = await eda.pcb_PrimitiveComponent.getAll();
let padInfo = null;
for (const c of comps || []) {
  const pins = await eda.pcb_PrimitiveComponent.getAllPinsByPrimitiveId(c.getState_PrimitiveId());
  for (const p of pins || []) if (Math.abs(p.x - 1059) < 8 && Math.abs(p.y - 808) < 8) padInfo = c.getState_Designator() + '.' + p.padNumber + ' net=' + (p.getState_Net ? p.getState_Net() : p.net);
}
out.pad = padInfo;
const net = padInfo && padInfo.split('net=')[1];
if (net === 'GND') {
  try { await eda.pcb_PrimitiveVia.create('GND', 1059, 808, 12, 24); out.padFix = 'via to L15 pour'; } catch (e) { out.padFix = 'ERR ' + e.message; }
}
// move R14,R13,D3,D4 another 55 down
for (const d of ['R14', 'R13', 'D3', 'D4']) {
  const c = (comps || []).find(x => x.getState_Designator() === d);
  if (c) await eda.pcb_PrimitiveComponent.modify(c.getState_PrimitiveId(), { y: Math.round(c.getState_Y() + 55) });
}
out.moved = ['R14', 'R13', 'D3', 'D4'];
// clear zone below for re-route
const lines = await eda.pcb_PrimitiveLine.getAll();
const delL = (lines || []).filter(l => (l.startX > 1950 && l.startX < 2700 && l.startY > 1650) || (l.endX > 1950 && l.endX < 2700 && l.endY > 1650)).map(l => l.primitiveId);
if (delL.length) await eda.pcb_PrimitiveLine.delete(delL);
const vias = await eda.pcb_PrimitiveVia.getAll();
const delV = (vias || []).filter(v => v.x > 1950 && v.x < 2700 && v.y > 1650).map(v => v.primitiveId);
if (delV.length) await eda.pcb_PrimitiveVia.delete(delV);
out.zoneDel = { lines: delL.length, vias: delV.length };
await eda.pcb_Document.save();
return out;
