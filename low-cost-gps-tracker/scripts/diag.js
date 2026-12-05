const tab = await eda.dmt_EditorControl.openDocument('77cc17c5bb230893').catch(() => null);
if (tab) await eda.dmt_EditorControl.waitForDocumentReady(tab);
const comps = await eda.pcb_PrimitiveComponent.getAll();
const want = ['J1', 'SW1', 'SW2', 'SW3', 'U12', 'ANT1', 'ANT2', 'BT1', 'BT2', 'U2', 'U1'];
const pos = (comps || []).filter(c => want.includes(c.getState_Designator())).map(c => `${c.getState_Designator()} (${c.getState_X()}, ${c.getState_Y()}) L${c.getState_Layer()}`);
const errs = await eda.pcb_Drc.check(false, true, false);
const list = Array.isArray(errs) ? errs : [];
const byType = {};
for (const e of list) { const k = (e.type ?? '?') + ' | ' + (e.rule ?? e.code ?? ''); byType[k] = (byType[k] || 0) + 1; }
const lines = await eda.pcb_PrimitiveLine.getAll();
return { pos, total: list.length, byType, tracks: (lines || []).length };
