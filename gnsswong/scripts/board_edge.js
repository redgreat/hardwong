const tab = await eda.dmt_EditorControl.openDocument('77cc17c5bb230893').catch(() => null);
if (tab) await eda.dmt_EditorControl.waitForDocumentReady(tab);
const lines = (await eda.pcb_PrimitiveLine.getAll()) || [];
const edges = lines.filter(l => l.layer === 13 || l.layer === 14 || (l.net === '' && !l.net));
// board outline: try layer names
const outline = lines.filter(l => l.layer === 13);
return { nLines: lines.length, outlineCount: outline.length, outline: outline.map(l=>[Math.round(l.startX),Math.round(l.startY),Math.round(l.endX),Math.round(l.endY)]).slice(0,20) };
