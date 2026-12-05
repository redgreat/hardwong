await eda.dmt_Project.waitForReady();
const boards = await eda.dmt_Board.getAllBoardsInfo();
const b = (boards || []).find(x => x.name === 'Board2');
if (!b) return { err: 'Board2 not found', boards: (boards || []).map(x => x.name) };
const tab = await eda.dmt_EditorControl.openDocument(b.pcb.uuid);
const ready = tab ? await eda.dmt_EditorControl.waitForDocumentReady(tab) : false;
const imported = await eda.pcb_Document.importChanges(b.schematic.uuid, true);
await eda.pcb_Document.importChanges; // no-op reference
const comps = await eda.pcb_PrimitiveComponent.getAll();
const nets = await eda.pcb_Net.getAll?.().catch(() => null);
return { pcb: b.pcb.uuid, sch: b.schematic.uuid, tab: tab ?? null, ready, imported: imported ?? null, comps: (comps || []).length, sample: (comps || []).slice(0, 5).map(c => ({ d: c.getState_Designator?.(), n: c.getState_Name?.() })), nets: Array.isArray(nets) ? nets.length : nets };
