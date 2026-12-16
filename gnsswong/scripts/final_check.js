const tab = await eda.dmt_EditorControl.openDocument('77cc17c5bb230893').catch(() => null);
if (tab) await eda.dmt_EditorControl.waitForDocumentReady(tab);
try { await eda.pcb_PrimitivePour.rebuildAllCopperRegions(); } catch (e) {}
await eda.pcb_Document.save();
const r = await eda.pcb_Drc.checkDetailed({ includeGroups: false }).catch(e => ({ err: e.message }));
return { total: r.totalCount, items: (r.violations || []).slice(0, 20).map(v => `${v.ruleName}|${v.errorType}|L${v.layerIds}|@${Math.round(v.position.x)},${Math.round(v.position.y)}|${v.obj1Type}-${v.obj2Type}`) };
