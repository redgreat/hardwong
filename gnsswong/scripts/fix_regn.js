const tab = await eda.dmt_EditorControl.openDocument('77cc17c5bb230893').catch(() => null);
if (tab) await eda.dmt_EditorControl.waitForDocumentReady(tab);
const lines = (await eda.pcb_PrimitiveLine.getAll()) || [];
// debris: REGN L2 segments in y1085-1115 zone (southward stubs)
const debris = lines.filter(l => l.net === 'REGN' && l.layer === 2 &&
  Math.min(l.startY, l.endY) >= 1085 && Math.max(l.startY, l.endY) <= 1120 &&
  l.startX > 2260 && l.startX < 2320);
const out = { debrisFound: debris.map(l => ({ id: l.primitiveId, x1: +l.startX.toFixed(1), y1: +l.startY.toFixed(1), x2: +l.endX.toFixed(1), y2: +l.endY.toFixed(1) })) };
if (debris.length) {
  await eda.pcb_PrimitiveLine.delete(debris.map(l => l.primitiveId));
  out.deleted = debris.length;
}
// also the vertical stub (2293,1043)->(2293,1090)
const stub2 = lines.filter(l => l.net === 'REGN' && l.layer === 2 && Math.abs(l.startX - 2293) < 1 && Math.abs(l.startY - 1043) < 2 && Math.abs(l.endY - 1090) < 2);
if (stub2.length) {
  await eda.pcb_PrimitiveLine.delete(stub2.map(l => l.primitiveId));
  out.deleted2 = stub2.length;
}
// create east-west link
const poly = eda.pcb_MathPolygon.createPolygon([2293, 1041, 'L', 2350, 1035]);
const p = await eda.pcb_PrimitivePolyline.create('REGN', 2, poly, 8);
out.link = !!(p && (p.primitiveId || p.id));
try { await eda.pcb_PrimitivePour.rebuildAllCopperRegions(); } catch (e) {}
await eda.pcb_Document.save();
const r = await eda.pcb_Drc.checkDetailed({ includeGroups: false }).catch(e => ({ err: e.message }));
out.total = r.totalCount;
out.noConn = (r.violations || []).filter(v => /No Connection/i.test(v.errorType || '')).map(v => `${v.obj1Type}@${Math.round(v.position.x)},${Math.round(v.position.y)}`);
return out;
