const tab = await eda.dmt_EditorControl.openDocument('77cc17c5bb230893').catch(() => null);
if (tab) await eda.dmt_EditorControl.waitForDocumentReady(tab);
const out = {};
const vias = (await eda.pcb_PrimitiveVia.getAll()) || [];
const v3 = vias.find(v => v.net === '+3V3' && Math.abs(v.x - 2313.4) < 2 && Math.abs(v.y - 1137.5) < 2);
if (!v3) return { err: 'via not found' };
// move via west to (2298,1145)
await eda.pcb_PrimitiveVia.modify(v3.primitiveId, { x: 2298, y: 1145 });
out.viaMoved = true;
// redraw connecting segments
const lines = (await eda.pcb_PrimitiveLine.getAll()) || [];
const conn = lines.filter(l => l.net === '+3V3' &&
  (Math.abs(l.startX - 2313.4) < 2 && Math.abs(l.startY - 1137.5) < 2 || Math.abs(l.endX - 2313.4) < 2 && Math.abs(l.endY - 1137.5) < 2));
out.conn = conn.map(l => ({ id: l.primitiveId.slice(0, 10), L: l.layer, x1: +l.startX.toFixed(1), y1: +l.startY.toFixed(1), x2: +l.endX.toFixed(1), y2: +l.endY.toFixed(1) }));
for (const l of conn) {
  const nx1 = Math.abs(l.startX - 2313.4) < 2 && Math.abs(l.startY - 1137.5) < 2 ? 2298 : l.startX;
  const ny1 = Math.abs(l.startX - 2313.4) < 2 && Math.abs(l.startY - 1137.5) < 2 ? 1145 : l.startY;
  const nx2 = Math.abs(l.endX - 2313.4) < 2 && Math.abs(l.endY - 1137.5) < 2 ? 2298 : l.endX;
  const ny2 = Math.abs(l.endX - 2313.4) < 2 && Math.abs(l.endY - 1137.5) < 2 ? 1145 : l.endY;
  await eda.pcb_PrimitiveLine.modify(l.primitiveId, { startX: nx1, startY: ny1, endX: nx2, endY: ny2 });
}
out.redrawn = conn.length;
return out;
