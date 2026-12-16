const tab = await eda.dmt_EditorControl.openDocument('77cc17c5bb230893').catch(() => null);
if (tab) await eda.dmt_EditorControl.waitForDocumentReady(tab);
const out = {};
// try old line API for one segment
try {
  const r = await eda.pcb_PrimitiveLine.create('PMID', 16, 2292, 1065, 2292, 1180, 6);
  out.lineApi = 'ok: ' + JSON.stringify(r && (r.primitiveId || r.id || typeof r));
} catch (e) { out.lineApi = 'ERR ' + e.message; }
// check if it persisted
const lines = (await eda.pcb_PrimitiveLine.getAll()) || [];
out.pmidLinesNow = lines.filter(l => l.net === 'PMID').length;
return out;
