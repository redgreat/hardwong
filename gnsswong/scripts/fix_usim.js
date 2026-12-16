const tab = await eda.dmt_EditorControl.openDocument('77cc17c5bb230893').catch(() => null);
if (tab) await eda.dmt_EditorControl.waitForDocumentReady(tab);
const out = {};
const lines = (await eda.pcb_PrimitiveLine.getAll()) || [];
const old = lines.find(l => l.net === 'USIM_DATA' && l.layer === 1 && Math.abs(l.startX - 506) < 2 && Math.abs(l.endX - 229) < 2);
if (old) { await eda.pcb_PrimitiveLine.delete([old.primitiveId]); out.del = true; }
const segs = [
  [506, 525, 492, 525], [492, 525, 478, 500], [478, 500, 424, 500], [424, 500, 410, 525], [410, 525, 229, 525],
];
for (const [x1, y1, x2, y2] of segs) {
  try { await eda.pcb_PrimitiveLine.create('USIM_DATA', 1, x1, y1, x2, y2, 10); } catch (e) { out.err = e.message.slice(0, 40); }
}
out.made = segs.length;
try { await eda.pcb_PrimitivePour.rebuildAllCopperRegions(); } catch (e) {}
await eda.pcb_Document.save();
const r = await eda.pcb_Drc.checkDetailed({ includeGroups: false }).catch(e => ({ err: e.message }));
out.total = r.totalCount;
out.viol = (r.violations || []).map(v => `${v.ruleName || ''}|${v.errorType}|@${Math.round(v.position.x)},${Math.round(v.position.y)}`);
return out;
