const tab = await eda.dmt_EditorControl.openDocument('77cc17c5bb230893').catch(() => null);
if (tab) await eda.dmt_EditorControl.waitForDocumentReady(tab);
const out = {};
const segs = [
  { L: 16, pts: [2276, 1053, 2292, 1065], w: 6 },
  { L: 16, pts: [2292, 1065, 2292, 1180], w: 6 },
  { L: 16, pts: [2292, 1180, 2628, 1180], w: 8 },
  { L: 16, pts: [2628, 1180, 2628, 835], w: 8 },
  { L: 16, pts: [2628, 835, 2475, 835], w: 8 },
  { L: 16, pts: [2475, 835, 2475, 852], w: 8 },
  { L: 2, pts: [2475, 852, 2475, 920], w: 8 },
];
const made = [];
for (const s of segs) {
  const [x1, y1, x2, y2] = s.pts;
  const poly = eda.pcb_MathPolygon.createPolygon([x1, y1, 'L', x2, y2]);
  const p = await eda.pcb_PrimitivePolyline.create('PMID', s.L, poly, s.w);
  made.push({ L: s.L, ok: !!p });
}
out.segs = made;
const v = await eda.pcb_PrimitiveVia.create('PMID', 2475, 852, 6, 12);
out.via = !!v;
try { await eda.pcb_PrimitivePour.rebuildAllCopperRegions(); } catch (e) {}
await eda.pcb_Document.save();
const r = await eda.pcb_Drc.checkDetailed({ includeGroups: false }).catch(e => ({ err: e.message }));
out.total = r.totalCount;
out.noConn = (r.violations || []).filter(v2 => /No Connection/i.test(v2.errorType || '')).length;
out.all = (r.violations || []).map(v2 => `${v2.ruleName}|${v2.errorType}|@${Math.round(v2.position.x)},${Math.round(v2.position.y)}`);
return out;
