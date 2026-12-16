const tab = await eda.dmt_EditorControl.openDocument('77cc17c5bb230893').catch(() => null);
if (tab) await eda.dmt_EditorControl.waitForDocumentReady(tab);
const lines = (await eda.pcb_PrimitiveLine.getAll()) || [];
const out = {};
out.vsys = lines.filter(l => l.net === 'VSYS' && l.layer === 2 && l.startY > 1000 && l.startY < 1320).map(l => ({ id: l.primitiveId.slice(0, 12), x1: +l.startX.toFixed(1), y1: +l.startY.toFixed(1), x2: +l.endX.toFixed(1), y2: +l.endY.toFixed(1), w: l.width }));
// identify mystery objects by id fragment
const ids = ['633c4ef35340', '5fefc0dc43c2', '5ef281195a8f'];
out.mystery = [];
for (const frag of ids) {
  const hit = lines.filter(l => l.primitiveId.startsWith(frag));
  for (const l of hit) out.mystery.push({ frag, net: l.net, L: l.layer, x1: +l.startX.toFixed(1), y1: +l.startY.toFixed(1), x2: +l.endX.toFixed(1), y2: +l.endY.toFixed(1), w: l.width });
}
// via e98ba6df
const vias = (await eda.pcb_PrimitiveVia.getAll()) || [];
const v = vias.filter(x => x.primitiveId.startsWith('e98ba6df'));
out.via = v.map(x => ({ net: x.net, x: x.x, y: x.y, d: x.diameter }));
// whats near (2361,1308)
out.near1308 = lines.filter(l => Math.min(l.startY, l.endY) <= 1320 && Math.max(l.startY, l.endY) >= 1296 && Math.min(l.startX, l.endX) <= 2400 && Math.max(l.startX, l.endX) >= 2340).map(l => ({ net: l.net, L: l.layer, x1: +l.startX.toFixed(1), y1: +l.startY.toFixed(1), x2: +l.endX.toFixed(1), y2: +l.endY.toFixed(1), w: l.width }));
return out;
