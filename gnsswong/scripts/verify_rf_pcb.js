// Verify PCB pad/net mapping for RF-reworked components (using global pad list).
const tab = await eda.dmt_EditorControl.openDocument('77cc17c5bb230893').catch(() => null);
if (tab) await eda.dmt_EditorControl.waitForDocumentReady(tab);
const comps = (await eda.pcb_PrimitiveComponent.getAll()) || [];
const allPads = (await eda.pcb_PrimitivePad.getAll()) || [];
const idmap = {};
for (const c of comps) {
  const des = c.designator;
  const cid = c.primitiveId || c.id;
  if (cid) idmap[cid] = des;
}
// inspect one pad raw to learn attribute names
const sample = allPads[0] ? Object.keys(allPads[0]) : [];
const out = { sampleKeys: sample, comps: {} };
for (const c of comps) {
  const des = c.designator;
  if (!['ANT1', 'R15', 'C21', 'C22', 'C23', 'L3', 'L4', 'ANT2'].includes(des)) continue;
  const cid = c.primitiveId || c.id;
  const pads = allPads.filter(p => (p.componentId || p.parentId || p.component) === cid || (typeof p.component === 'object' && p.component && (p.component.primitiveId === cid)));
  out.comps[des] = {
    layer: c.layer, x: c.x, y: c.y, rot: c.rotation,
    fp: c.footprint && c.footprint.name,
    cid,
    pads: pads.map(p => ({ num: p.number, net: p.net, x: p.x, y: p.y, layer: p.layerId || p.layer })),
  };
}
return out;
