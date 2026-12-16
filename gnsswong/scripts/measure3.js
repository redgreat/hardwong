const tab = await eda.dmt_EditorControl.openDocument('77cc17c5bb230893').catch(() => null);
if (tab) await eda.dmt_EditorControl.waitForDocumentReady(tab);
const lines = (await eda.pcb_PrimitiveLine.getAll()) || [];
const out = {};
const big = lines.find(l => l.net === 'VSYS' && Math.abs(l.startX - 2360.6) < 1 && l.startY > 1400);
out.bigVertW = big ? big.lineWidth : null;
const l16wall = lines.filter(l => l.layer === 16 && Math.min(l.startY, l.endY) < 1320 && Math.max(l.startY, l.endY) > 1295 && Math.min(l.startX, l.endX) < 2420 && Math.max(l.startX, l.endX) > 2300);
out.l16near1308 = l16wall.map(l => ({ net: l.net, x1: +l.startX.toFixed(0), y1: +l.startY.toFixed(0), x2: +l.endX.toFixed(0), y2: +l.endY.toFixed(0), w: l.lineWidth }));
return out;
