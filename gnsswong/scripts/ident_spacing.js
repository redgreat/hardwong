const tab = await eda.dmt_EditorControl.openDocument('77cc17c5bb230893').catch(() => null);
if (tab) await eda.dmt_EditorControl.waitForDocumentReady(tab);
const out = {};
const lines = (await eda.pcb_PrimitiveLine.getAll()) || [];
const vias = (await eda.pcb_PrimitiveVia.getAll()) || [];
// @905,327: pad 469086f8 vs via 768b8e39
const v1 = vias.find(v => v.primitiveId.startsWith('768b8e39'));
if (v1) out.via905 = { net: v1.net, x: v1.x, y: v1.y, d: v1.diameter };
// @1094,490: pad 70bd5087 vs via 31b327ab
const v2 = vias.find(v => v.primitiveId.startsWith('31b327ab'));
if (v2) out.via1094 = { net: v2.net, x: v2.x, y: v2.y, d: v2.diameter };
// @451,525 track 35b2a819
const t3 = lines.find(l => l.primitiveId.startsWith('35b2a819'));
if (t3) out.track451 = { net: t3.net, L: t3.layer, x1: +t3.startX.toFixed(1), y1: +t3.startY.toFixed(1), x2: +t3.endX.toFixed(1), y2: +t3.endY.toFixed(1), w: t3.lineWidth };
return out;
