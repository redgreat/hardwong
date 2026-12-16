const tab = await eda.dmt_EditorControl.openDocument('77cc17c5bb230893').catch(() => null);
if (tab) await eda.dmt_EditorControl.waitForDocumentReady(tab);
const r = await eda.pcb_Drc.checkDetailed({ includeGroups: false }).catch(e => ({ err: e.message }));
if (r.err) return { err: r.err };
const vs = r.violations || [];
const out = vs.map(x => ({
  et: x.errorType,
  pos: x.position ? { x: +x.position.x.toFixed(1), y: +x.position.y.toFixed(1) } : null,
  o1: x.obj1Type, o2: x.obj2Type,
  o1id: x.obj1, o2id: x.obj2,
  layers: x.layerIds,
  min: x.minDistance,
}));
return { n: vs.length, out };
