const tab = await eda.dmt_EditorControl.openDocument('77cc17c5bb230893').catch(() => null);
if (tab) await eda.dmt_EditorControl.waitForDocumentReady(tab);
const out = {};
const lines = (await eda.pcb_PrimitiveLine.getAll()) || [];
for (const l of lines.filter(x => x.net === 'PMID' && x.lineWidth <= 6)) {
  const isDescent = Math.abs(l.startX - l.endX) < 1 && l.startX > 2300;
  const nw = isDescent ? 8 : 12;
  try {
    await eda.pcb_PrimitiveLine.modify(l.primitiveId, { lineWidth: nw });
    out['w_' + l.primitiveId.slice(0, 8)] = nw;
  } catch (e) { out['w_' + l.primitiveId.slice(0, 8)] = 'ERR ' + e.message.slice(0, 40); }
}
try { await eda.pcb_PrimitivePour.rebuildAllCopperRegions(); } catch (e) {}
await eda.pcb_Document.save();
const r = await eda.pcb_Drc.checkDetailed({ includeGroups: false }).catch(e => ({ err: e.message }));
out.total = r.totalCount;
out.viol = (r.violations || []).map(v => `${v.ruleName || ''}|${v.errorType}|@${Math.round(v.position.x)},${Math.round(v.position.y)}`);
return out;
