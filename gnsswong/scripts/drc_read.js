const tab = await eda.dmt_EditorControl.openDocument('77cc17c5bb230893').catch(() => null);
if (tab) await eda.dmt_EditorControl.waitForDocumentReady(tab);
const r = await eda.pcb_Drc.checkDetailed({ includeGroups: false });
const flat = (r.violations || []).map(v => `${v.ruleName}|${v.errorType}|L${v.layerIds}|@${Math.round(v.position.x)},${Math.round(v.position.y)}|${v.obj1Type}-${v.obj2Type}|${(v.explanation||'').slice(0,60)}`);
return { total: r.totalCount, items: flat };
