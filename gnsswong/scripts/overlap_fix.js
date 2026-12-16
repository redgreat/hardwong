const tab = await eda.dmt_EditorControl.openDocument('77cc17c5bb230893').catch(() => null);
if (tab) await eda.dmt_EditorControl.waitForDocumentReady(tab);
const out = {};
const lines = (await eda.pcb_PrimitiveLine.getAll()) || [];
// extend through via (2323,1300): L2 descent end 1300->1306; L16 eastward start 2323->2317
for (const l of lines.filter(x => x.net === 'PMID')) {
  let m = null;
  if (l.layer === 2 && Math.abs(l.startX - 2323) < 1 && Math.abs(l.endY - 1300) < 1) m = { endY: 1306 };
  if (l.layer === 16 && Math.abs(l.startX - 2323) < 1 && Math.abs(l.startY - 1300) < 1 && Math.abs(l.endX - 2410) < 1) m = { startX: 2317 };
  if (l.layer === 16 && Math.abs(l.startX - 2475) < 1 && Math.abs(l.endY - 852) < 1 && Math.abs(l.startY - 835) < 1) m = { endY: 858 };
  if (l.layer === 2 && Math.abs(l.startX - 2475) < 1 && Math.abs(l.startY - 852) < 1) m = { startY: 846 };
  if (m) { await eda.pcb_PrimitiveLine.modify(l.primitiveId, m); out['mod_' + l.primitiveId.slice(0, 8)] = JSON.stringify(m); }
}
try { await eda.pcb_PrimitivePour.rebuildAllCopperRegions(); } catch (e) {}
await eda.pcb_Document.save();
const r = await eda.pcb_Drc.checkDetailed({ includeGroups: false }).catch(e => ({ err: e.message }));
out.noConn = (r.violations || []).filter(v => /No Connection/i.test(v.errorType || '')).map(v => `@${Math.round(v.position.x)},${Math.round(v.position.y)}`);
out.total = r.totalCount;
return out;
