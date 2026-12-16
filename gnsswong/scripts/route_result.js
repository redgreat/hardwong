const id = (typeof __CLI__ !== 'undefined' && __CLI__.args && __CLI__.args.job) || 'autoroute-3';
const st = await eda.pcb_Document.getAutoJobStatus(id);
const log = await eda.pcb_Document.getAutoJobLog(id).catch(e => ({ err: e.message }));
const msgs = (log && log.logs ? log.logs : []).map(l => l.message);
const lines = await eda.pcb_PrimitiveLine.getAll();
const vias = await eda.pcb_PrimitiveVia.getAll();
return { status: st ?? null, lines: (lines || []).length, vias: (vias || []).length, routab: msgs.filter(m => /Routab|completed: (true|false)/.test(m)).slice(-4) };
