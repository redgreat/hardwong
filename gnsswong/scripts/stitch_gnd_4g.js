const tab = await eda.dmt_EditorControl.openDocument('77cc17c5bb230893').catch(() => null);
if (tab) await eda.dmt_EditorControl.waitForDocumentReady(tab);
const segs = [
  [905, 338, 905, 485],
  [905, 485, 1080, 485],
  [1000, 448, 1000, 485],
];
const made = [];
for (const [x1, y1, x2, y2] of segs) {
  const poly = eda.pcb_MathPolygon.createPolygon([x1, y1, 'L', x2, y2]);
  const p = await eda.pcb_PrimitivePolyline.create('GND', 2, poly, 8);
  made.push({ ok: !!p, id: p && (p.primitiveId || p.id) });
}
try { await eda.pcb_PrimitivePour.rebuildAllCopperRegions(); } catch (e) {}
await eda.pcb_Document.save();
const r = await eda.pcb_Drc.checkDetailed({ includeGroups: false }).catch(e => ({ err: e.message }));
return { made, total: r.totalCount, noConn: (r.violations || []).filter(v => /No Connection/i.test(v.errorType || '')).map(v => `${v.obj1Type}@${Math.round(v.position.x)},${Math.round(v.position.y)}`) };
