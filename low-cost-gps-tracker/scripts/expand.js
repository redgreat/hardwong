const tab = await eda.dmt_EditorControl.openDocument('77cc17c5bb230893').catch(() => null);
if (tab) await eda.dmt_EditorControl.waitForDocumentReady(tab);
const out = {};
const W = 2700, H = 2150;
// enlarge outline
const polys = await eda.pcb_PrimitivePolyline.getAll();
const outl = (polys || []).filter(p => p.getState_Layer() === 11).map(p => p.getState_PrimitiveId());
if (outl.length) await eda.pcb_PrimitivePolyline.delete(outl);
await eda.pcb_PrimitivePolyline.create('', 11, eda.pcb_MathPolygon.createPolygon([0, 0, 'L', W, 0, W, H, 0, H, 0, 0]), 10, false);
// rebuild L15 pour with new height
const pours = await eda.pcb_PrimitivePour.getAll();
const pIds = (pours || []).map(p => p.getState_PrimitiveId());
if (pIds.length) await eda.pcb_PrimitivePour.delete(pIds);
const top = 430;
const poly = eda.pcb_MathPolygon.createPolygon([0, top, 'L', W - 420, top, W - 420, 1220, W, 1220, W, H, 0, H, 0, top]);
await eda.pcb_PrimitivePour.create('GND', 15, poly, 'solid', false, 'GND', 0, 10, false);
// spread the four colliding parts into the new space
const comps = await eda.pcb_PrimitiveComponent.getAll();
const target = { R14: [2030, 1820], D3: [1990, 1950], R13: [2350, 1800], D4: [2330, 1930] };
for (const [d, [x, y]] of Object.entries(target)) {
  const c = (comps || []).find(v => v.getState_Designator() === d);
  if (c) await eda.pcb_PrimitiveComponent.modify(c.getState_PrimitiveId(), { x, y });
}
// clear bottom-right zone lines for re-route
const lines = await eda.pcb_PrimitiveLine.getAll();
const delL = (lines || []).filter(l => (l.startX > 1900 && l.startY > 1550) || (l.endX > 1900 && l.endY > 1550)).map(l => l.primitiveId);
if (delL.length) await eda.pcb_PrimitiveLine.delete(delL);
const vias = await eda.pcb_PrimitiveVia.getAll();
const delV = (vias || []).filter(v => v.x > 1900 && v.y > 1550).map(v => v.primitiveId);
if (delV.length) await eda.pcb_PrimitiveVia.delete(delV);
out.zoneDel = { lines: delL.length, vias: delV.length };
// U1.49 GND: replace my colliding via; put via at existing stub end (1137,808) into L15 pour
const myVia = (vias || []).filter(v => Math.abs(v.x - 1059) < 6 && Math.abs(v.y - 808) < 6).map(v => v.primitiveId);
if (myVia.length) await eda.pcb_PrimitiveVia.delete(myVia);
try { await eda.pcb_PrimitiveVia.create('GND', 1137, 808, 12, 24); out.u1gnd = 'via@1137,808'; } catch (e) { out.u1gnd = 'ERR ' + e.message; }
await eda.pcb_Document.save();
return out;
