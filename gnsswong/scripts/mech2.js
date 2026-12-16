const tab = await eda.dmt_EditorControl.openDocument('77cc17c5bb230893').catch(() => null);
if (tab) await eda.dmt_EditorControl.waitForDocumentReady(tab);
const comps = (await eda.pcb_PrimitiveComponent.getAll()) || [];
const out = [];
for (const c of comps) {
  const des = c.designator ?? c.getState_Designator?.();
  if (!/^(SW|D\d|J|U12|ANT)/.test(des)) continue;
  out.push({ des, x: +(c.x ?? c.getState_x?.() ?? 0).toFixed(1), y: +(c.y ?? c.getState_y?.() ?? 0).toFixed(1), L: c.layer ?? c.getState_Layer?.(), rot: c.rotation ?? 0 });
}
// all TH pads with holes (mounting)
const pads = [];
try {
  const all = await eda.pcb_PrimitivePad.getAll?.().catch(() => null);
  if (all) for (const p of all) {
    if (p.holeDiameter > 25) pads.push({ x: p.x, y: p.y, hole: p.holeDiameter, net: p.net });
  }
} catch (e) {}
return { comps: out.sort((a, b) => a.des.localeCompare(b.des)), thPads: pads };
