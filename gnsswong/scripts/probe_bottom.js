const tab = await eda.dmt_EditorControl.openDocument('77cc17c5bb230893').catch(() => null);
if (tab) await eda.dmt_EditorControl.waitForDocumentReady(tab);
const out = {};
const comps = await eda.pcb_PrimitiveComponent.getAll();
// components in the bottom strip y>1550
out.bottom = (comps || []).filter(c => c.getState_Y() > 1500).map(c => c.getState_Designator() + '@' + Math.round(c.getState_X()) + ',' + Math.round(c.getState_Y()));
// net of L2 track near (1044,808)
const lines = await eda.pcb_PrimitiveLine.getAll();
out.near808 = (lines || []).filter(l => (Math.abs(l.startY - 808) < 12 && Math.abs(l.startX - 1050) < 40) || (Math.abs(l.endY - 808) < 12 && Math.abs(l.endX - 1050) < 40)).map(l => `${l.net} L${l.layer} ${Math.round(l.startX)},${Math.round(l.startY)}->${Math.round(l.endX)},${Math.round(l.endY)}`);
// the orphan objects
const vias = await eda.pcb_PrimitiveVia.getAll();
out.via1962 = (vias || []).filter(v => Math.abs(v.x - 1962) < 8 && Math.abs(v.y - 1640) < 8).map(v => v.net + ' ' + v.primitiveId);
out.track1989 = (lines || []).filter(l => Math.abs(l.startX - 1989) < 15 && Math.abs(l.startY - 1613) < 15 || Math.abs(l.endX - 1989) < 15 && Math.abs(l.endY - 1613) < 15).map(l => `${l.net} L${l.layer} ${Math.round(l.startX)},${Math.round(l.startY)}->${Math.round(l.endX)},${Math.round(l.endY)}`);
return out;
