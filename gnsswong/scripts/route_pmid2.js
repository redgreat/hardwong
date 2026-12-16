const tab = await eda.dmt_EditorControl.openDocument('77cc17c5bb230893').catch(() => null);
if (tab) await eda.dmt_EditorControl.waitForDocumentReady(tab);
const out = {};
// delete all PMID polylines (silent-failure type)
const polys = (await eda.pcb_PrimitivePolyline.getAll()) || [];
const pp = polys.filter(l => l.net === 'PMID');
if (pp.length) await eda.pcb_PrimitivePolyline.delete(pp.map(l => l.primitiveId));
out.polysDeleted = pp.length;
// also delete the one test line to avoid dupes
const lines0 = (await eda.pcb_PrimitiveLine.getAll()) || [];
const dup = lines0.filter(l => l.net === 'PMID');
if (dup.length) await eda.pcb_PrimitiveLine.delete(dup.map(l => l.primitiveId));
out.linesDeleted = dup.length;

const segs = [
  [16, 2276, 1053, 2292, 1065, 6],
  [16, 2292, 1065, 2292, 1180, 6],
  [16, 2292, 1180, 2628, 1180, 8],
  [16, 2628, 1180, 2628, 835, 8],
  [16, 2628, 835, 2475, 835, 8],
  [16, 2475, 835, 2475, 852, 8],
  [2, 2475, 852, 2475, 920, 8],
];
const made = [];
for (const [L, x1, y1, x2, y2, w] of segs) {
  try {
    const r = await eda.pcb_PrimitiveLine.create('PMID', L, x1, y1, x2, y2, w);
    made.push({ L, ok: !!r });
  } catch (e) { made.push({ L, err: e.message.slice(0, 60) }); }
}
out.made = made;
try { await eda.pcb_PrimitivePour.rebuildAllCopperRegions(); } catch (e) {}
await eda.pcb_Document.save();
const r = await eda.pcb_Drc.checkDetailed({ includeGroups: false }).catch(e => ({ err: e.message }));
out.total = r.totalCount;
out.noConn = (r.violations || []).filter(v => /No Connection/i.test(v.errorType || '')).map(v => `@${Math.round(v.position.x)},${Math.round(v.position.y)}`);
return out;
