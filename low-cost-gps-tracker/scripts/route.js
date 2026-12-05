// Autorouting as a background job. Pass {"action":"start"} to start, or {"action":"status"} to poll.
const A = (typeof __CLI__ !== 'undefined' && __CLI__.args) || {};
if (A.action === 'start') {
  let tab = null;
  for (let i = 0; i < 10 && !tab; i++) { tab = await eda.dmt_EditorControl.openDocument('77cc17c5bb230893').catch(() => null); if (!tab) await new Promise(r => setTimeout(r, 2000)); }
  await eda.dmt_EditorControl.waitForDocumentReady(tab);
  const job = await eda.pcb_Document.startAutoRouting({ optimization: A.optimization ?? 1 });
  return { job: job ?? null };
}
const st = await eda.pcb_Document.getAutoJobStatus('autoroute-12');
const log = await eda.pcb_Document.getAutoJobLog('autoroute-12');
const lines = await eda.pcb_PrimitiveLine.getAll();
const tail = (log && log.logs ? log.logs : []).slice(-8).map(l => l.message);
return { status: st ?? null, tracks: (lines || []).length, tail };
