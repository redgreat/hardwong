const tab = await eda.dmt_EditorControl.openDocument('77cc17c5bb230893').catch(() => null);
if (tab) await eda.dmt_EditorControl.waitForDocumentReady(tab);
const vias = (await eda.pcb_PrimitiveVia.getAll()) || [];
const mine = vias.filter(v => v.net === 'PMID').map(v => ({ x: v.x, y: v.y, d: v.diameter, hole: v.holeDiameter, id: v.primitiveId.slice(0, 10) }));
const regn = vias.filter(v => v.net === 'REGN').map(v => ({ x: v.x, y: v.y, d: v.diameter, hole: v.holeDiameter }));
const lines = (await eda.pcb_PrimitiveLine.getAll()) || [];
const near = lines.filter(l => l.net === 'PMID' && Math.min(l.startX, l.endX) <= 2340 && Math.max(l.startX, l.endX) >= 2300 && Math.min(l.startY, l.endY) <= 1310 && Math.max(l.startY, l.endY) >= 1290).map(l => ({ L: l.layer, x1: +l.startX.toFixed(2), y1: +l.startY.toFixed(2), x2: +l.endX.toFixed(2), y2: +l.endY.toFixed(2) }));
return { mine, regn, nearViaEast: near };
