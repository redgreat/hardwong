const tab = await eda.dmt_EditorControl.openDocument('77cc17c5bb230893').catch(() => null);
if (tab) await eda.dmt_EditorControl.waitForDocumentReady(tab);
const comps = (await eda.pcb_PrimitiveComponent.getAll()) || [];
const near = comps.filter(c => {
  const x = c.x ?? c.getState_x?.() ?? 0, y = c.y ?? c.getState_y?.() ?? 0;
  return x > 250 && x < 700 && y > 350 && y < 800;
}).map(c => ({ des: c.designator ?? c.getState_Designator?.(), x: c.x ?? c.getState_x?.(), y: c.y ?? c.getState_y?.() }));
return near;
