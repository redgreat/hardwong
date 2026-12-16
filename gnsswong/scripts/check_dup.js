const tab = await eda.dmt_EditorControl.openDocument('77cc17c5bb230893').catch(() => null);
if (tab) await eda.dmt_EditorControl.waitForDocumentReady(tab);
const lines = (await eda.pcb_PrimitiveLine.getAll()) || [];
const vvert = lines.filter(l => l.net === 'VSYS' && l.layer === 2 && Math.abs(l.startX - l.endX) < 0.5 && l.startX > 2330 && l.startX < 2400 && Math.min(l.startY, l.endY) < 1260 && Math.max(l.startY, l.endY) > 1150);
return vvert.map(l => ({ id: l.primitiveId.slice(0, 10), x: +l.startX.toFixed(1), y1: +l.startY.toFixed(1), y2: +l.endY.toFixed(1), w: l.lineWidth }));
