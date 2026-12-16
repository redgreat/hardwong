const tab = await eda.dmt_EditorControl.openDocument('77cc17c5bb230893').catch(() => null);
if (tab) await eda.dmt_EditorControl.waitForDocumentReady(tab);
const out = {};
// delete all existing PMID lines (will recreate)
const lines = (await eda.pcb_PrimitiveLine.getAll()) || [];
const pmid = lines.filter(l => l.net === 'PMID');
if (pmid.length) await eda.pcb_PrimitiveLine.delete(pmid.map(l => l.primitiveId));
out.deleted = pmid.length;

const segs = [
  [2, 2276, 1053, 2295, 1065, 6],
  [2, 2295, 1065, 2323, 1065, 6],
  [2, 2323, 1065, 2323, 1300, 6],
  [16, 2323, 1300, 2410, 1300, 8],
  [16, 2410, 1300, 2430, 1315, 8],
  [16, 2430, 1315, 2628, 1315, 8],
  [16, 2628, 1315, 2628, 835, 8],
  [16, 2628, 835, 2475, 835, 8],
  [16, 2475, 835, 2475, 852, 8],
  [2, 2475, 852, 2475, 920, 8],
];
const made = [];
for (const [L, x1, y1, x2, y2, w] of segs) {
  try { made.push(!!await eda.pcb_PrimitiveLine.create('PMID', L, x1, y1, x2, y2, w)); }
  catch (e) { made.push('ERR'); }
}
out.made = made.join(',');
try { await eda.pcb_PrimitiveVia.create('PMID', 2323, 1300, 6, 12); out.v1 = 1; } catch (e) { out.v1 = e.message.slice(0, 40); }
try { await eda.pcb_PrimitiveVia.create('PMID', 2475, 852, 6, 12); out.v2 = 1; } catch (e) { out.v2 = e.message.slice(0, 40); }
try { await eda.pcb_PrimitivePour.rebuildAllCopperRegions(); } catch (e) {}
await eda.pcb_Document.save();
const r = await eda.pcb_Drc.checkDetailed({ includeGroups: false }).catch(e => ({ err: e.message }));
out.total = r.totalCount;
out.noConn = (r.violations || []).filter(v => /No Connection/i.test(v.errorType || '')).length;
out.viol = (r.violations || []).map(v => `${v.errorType}|@${Math.round(v.position.x)},${Math.round(v.position.y)}`);
return out;
