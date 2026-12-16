const tab = await eda.dmt_EditorControl.openDocument('77cc17c5bb230893').catch(() => null);
if (tab) await eda.dmt_EditorControl.waitForDocumentReady(tab);
const out = {};
const segs = [
  [2, 2276, 1053, 2295, 1065, 6],
  [2, 2295, 1065, 2335, 1065, 6],
  [2, 2335, 1065, 2335, 1308, 6],
  [2, 2335, 1308, 2628, 1308, 8],
  [2, 2628, 1308, 2628, 835, 8],
  [2, 2628, 835, 2475, 835, 8],
  [2, 2475, 835, 2475, 920, 8],
];
const made = [];
for (const [L, x1, y1, x2, y2, w] of segs) {
  try {
    const r = await eda.pcb_PrimitiveLine.create('PMID', L, x1, y1, x2, y2, w);
    made.push(!!r);
  } catch (e) { made.push('ERR'); }
}
out.made = made.join(',');
try { await eda.pcb_PrimitivePour.rebuildAllCopperRegions(); } catch (e) {}
await eda.pcb_Document.save();
const r = await eda.pcb_Drc.checkDetailed({ includeGroups: false }).catch(e => ({ err: e.message }));
out.total = r.totalCount;
out.noConn = (r.violations || []).filter(v => /No Connection/i.test(v.errorType || '')).length;
out.viol = (r.violations || []).map(v => `${v.ruleName}|${v.errorType}|@${Math.round(v.position.x)},${Math.round(v.position.y)}`);
return out;
