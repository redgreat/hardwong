const tab = await eda.dmt_EditorControl.openDocument('77cc17c5bb230893').catch(() => null);
if (tab) await eda.dmt_EditorControl.waitForDocumentReady(tab);
const comps = (await eda.pcb_PrimitiveComponent.getAll()) || [];
const out = { bottom: [], top: [], holes: [] };
for (const c of comps) {
  const des = c.designator ?? c.getState_Designator?.();
  const x = +(c.x ?? c.getState_x?.() ?? 0).toFixed(1);
  const y = +(c.y ?? c.getState_y?.() ?? 0).toFixed(1);
  const layer = c.layer ?? c.getState_Layer?.();
  const rot = c.rotation ?? c.getState_Rotation?.();
  const rec = { des, x, y, rot };
  if (/^(SW|D\d|J\d|U12|ANT|BT)/.test(des)) (layer === 2 ? out.bottom : out.top).push(rec);
}
// mounting holes: look for large holes/vias near corners
const vias = (await eda.pcb_PrimitiveVia.getAll()) || [];
const big = vias.filter(v => v.diameter > 30).map(v => ({ x: v.x, y: v.y, d: v.diameter, hole: v.holeDiameter }));
out.bigVias = big;
return out;
