const tab = await eda.dmt_EditorControl.openDocument('77cc17c5bb230893').catch(() => null);
if (tab) await eda.dmt_EditorControl.waitForDocumentReady(tab);
const lines = (await eda.pcb_PrimitiveLine.getAll()) || [];
const g = lines.filter(l => l.net === 'GND' && l.layer === 2 && l.startX >= 900 && l.startX <= 1085 && l.startY >= 330 && l.startY <= 490);
return { gndSegs: g.map(l => ({ x1: +l.startX.toFixed(1), y1: +l.startY.toFixed(1), x2: +l.endX.toFixed(1), y2: +l.endY.toFixed(1), w: l.width })) };
