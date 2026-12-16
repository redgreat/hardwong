const tab = await eda.dmt_EditorControl.openDocument('77cc17c5bb230893').catch(() => null);
if (tab) await eda.dmt_EditorControl.waitForDocumentReady(tab);
const out = {};
const lines = (await eda.pcb_PrimitiveLine.getAll()) || [];
const pmid = lines.filter(l => l.net === 'PMID');
if (pmid.length) await eda.pcb_PrimitiveLine.delete(pmid.map(l => l.primitiveId));
out.linesDel = pmid.length;
const vias = (await eda.pcb_PrimitiveVia.getAll()) || [];
const pv = vias.filter(v => v.net === 'PMID' && !(Math.abs(v.x - 2276) < 2 && Math.abs(v.y - 1053) < 2));
if (pv.length) await eda.pcb_PrimitiveVia.delete(pv.map(v => v.primitiveId));
out.viasDel = pv.length;

const segs = [
  [2, 2276, 1053, 2295, 1065, 6],
  [2, 2295, 1065, 2335, 1065, 6],
  [2, 2335, 1065, 2335, 1294, 6],
  [16, 2335, 1288, 2365, 1315, 8],
  [16, 2365, 1315, 2628, 1315, 8],
  [16, 2628, 1315, 2628, 835, 8],
  [16, 2628, 835, 2482, 835, 8],
  [16, 2482, 835, 2482, 844, 8],
  [2, 2482, 844, 2482, 930, 8],
];
const made = [];
for (const [L, x1, y1, x2, y2, w] of segs) {
  try { made.push(!!await eda.pcb_PrimitiveLine.create('PMID', L, x1, y1, x2, y2, w)); }
  catch (e) { made.push('ERR'); }
}
out.made = made.join(',');
try { await eda.pcb_PrimitiveVia.create('PMID', 2335, 1288, 6, 12); out.v1 = 1; } catch (e) { out.v1 = e.message.slice(0, 40); }
try { await eda.pcb_PrimitiveVia.create('PMID', 2482, 838, 6, 12); out.v2 = 1; } catch (e) { out.v2 = e.message.slice(0, 40); }
try { await eda.pcb_PrimitivePour.rebuildAllCopperRegions(); } catch (e) {}
await eda.pcb_Document.save();
const r = await eda.pcb_Drc.checkDetailed({ includeGroups: false }).catch(e => ({ err: e.message }));
out.total = r.totalCount;
out.noConn = (r.violations || []).filter(v => /No Connection/i.test(v.errorType || '')).map(v => `@${Math.round(v.position.x)},${Math.round(v.position.y)}`);
out.viol = (r.violations || []).filter(v => !/No Connection/i.test(v.errorType || '')).map(v => `${v.errorType}|@${Math.round(v.position.x)},${Math.round(v.position.y)}`);
return out;
