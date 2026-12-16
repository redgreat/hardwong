const tab = await eda.dmt_EditorControl.openDocument('77cc17c5bb230893').catch(() => null);
if (tab) await eda.dmt_EditorControl.waitForDocumentReady(tab);
const lines = (await eda.pcb_PrimitiveLine.getAll()) || [];
const out = {};
for (const frag of ['274e42afcaaa', '01cb346e6ef0', '6933e230851c', '1dfef27b46d2', 'e6b0df53c025']) {
  const hit = lines.find(l => l.primitiveId.startsWith(frag.slice(0, 12)));
  if (hit) out[frag.slice(0, 8)] = { net: hit.net, L: hit.layer, x1: +hit.startX.toFixed(1), y1: +hit.startY.toFixed(1), x2: +hit.endX.toFixed(1), y2: +hit.endY.toFixed(1), w: hit.lineWidth };
}
return out;
