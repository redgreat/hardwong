const tab = await eda.dmt_EditorControl.openDocument('77cc17c5bb230893').catch(() => null);
if (tab) await eda.dmt_EditorControl.waitForDocumentReady(tab);
const lines = (await eda.pcb_PrimitiveLine.getAll()) || [];
const d = lines.find(l => l.primitiveId.startsWith('01cb346e'));
if (d) await eda.pcb_PrimitiveLine.modify(d.primitiveId, { lineWidth: 6 });
try { await eda.pcb_PrimitivePour.rebuildAllCopperRegions(); } catch (e) {}
const r = await eda.pcb_Drc.checkDetailed({ includeGroups: false }).catch(e => ({ err: e.message }));
return { viol: (r.violations || []).filter(v => /Track Error|2330|2335/.test((v.errorType || '') + Math.round(v.position.x))).map(v => `${v.errorType}|@${Math.round(v.position.x)},${Math.round(v.position.y)}`) };
