const tab = await eda.dmt_EditorControl.openDocument('77cc17c5bb230893').catch(() => null);
if (tab) await eda.dmt_EditorControl.waitForDocumentReady(tab);
const out = {};
const lines = await eda.pcb_PrimitiveLine.getAll();
const vias = await eda.pcb_PrimitiveVia.getAll();
// All objects I added sit at these known coords (lines by endpoint proximity)
const pts = [
  [2189, 1413], [2189, 1448], [2189, 1475], [2538, 1448], [2538, 1475], [2538, 1557],
  [2208, 1413], [2208, 1445], [1887, 1445], [1887, 1472],
  [2626, 960], [2626, 1240], [2626, 1250], [1232, 411], [1232, 450], [1232, 460],
  [1304, 476], [1304, 490], [2546, 1327], [2000, 1292],
  [918, 631], [984, 571], [1932, 1231], [1932, 1370], [2115, 1366], [2115, 1254],
];
const near = (x, y) => pts.some(([px, py]) => Math.abs(x - px) < 8 && Math.abs(y - py) < 8);
const delL = (lines || []).filter(l => near(l.startX, l.startY) && near(l.endX, l.endY)).map(l => l.primitiveId);
const delV = (vias || []).filter(v => near(v.x, v.y)).map(v => v.primitiveId);
try { if (delL.length) await eda.pcb_PrimitiveLine.delete(delL); } catch (e) { out.e1 = e.message; }
try { if (delV.length) await eda.pcb_PrimitiveVia.delete(delV); } catch (e) { out.e2 = e.message; }
out.deleted = { lines: delL.length, vias: delV.length };
// Move the cluster under U7 down 70mil to open the corridor: components with center in box
const comps = await eda.pcb_PrimitiveComponent.getAll();
const moved = [];
for (const c of comps || []) {
  const d = c.getState_Designator(), cx = c.getState_X(), cy = c.getState_Y();
  if (cx > 2050 && cx < 2650 && cy > 1430 && cy < 1700) {
    try { await eda.pcb_PrimitiveComponent.modify(c.getState_PrimitiveId(), { y: Math.round(cy + 70) }); moved.push(d); } catch (e) { moved.push(d + ':ERR'); }
  }
}
out.moved = moved;
// Delete lines/vias that touch the moved parts' old area (they dangle now)
const lines2 = await eda.pcb_PrimitiveLine.getAll();
const delL2 = (lines2 || []).filter(l => (l.startX > 2050 && l.startX < 2650 && l.startY > 1420 && l.startY < 1780) || (l.endX > 2050 && l.endX < 2650 && l.endY > 1420 && l.endY < 1780)).map(l => l.primitiveId);
const vias2 = await eda.pcb_PrimitiveVia.getAll();
const delV2 = (vias2 || []).filter(v => v.x > 2050 && v.x < 2650 && v.y > 1420 && v.y < 1780).map(v => v.primitiveId);
try { if (delL2.length) await eda.pcb_PrimitiveLine.delete(delL2); } catch (e) { out.e3 = e.message; }
try { if (delV2.length) await eda.pcb_PrimitiveVia.delete(delV2); } catch (e) { out.e4 = e.message; }
out.zoneDel = { lines: delL2.length, vias: delV2.length };
await eda.pcb_Document.save();
return out;
