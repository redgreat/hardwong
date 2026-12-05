const tab = await eda.dmt_EditorControl.openDocument('77cc17c5bb230893').catch(() => null);
if (tab) await eda.dmt_EditorControl.waitForDocumentReady(tab);
const out = {};
const comps = await eda.pcb_PrimitiveComponent.getAll();
const owners = {};
for (const c of comps || []) {
  const pins = await eda.pcb_PrimitiveComponent.getAllPinsByPrimitiveId(c.getState_PrimitiveId());
  for (const p of pins || []) {
    for (const [vx, vy] of [[2140, 1710], [2080, 1710], [2080, 1680], [2240, 1750], [2240, 1720]]) {
      const sh = p.pad; const w = Number.isFinite(sh?.[1]) ? sh[1] : 40, h = Number.isFinite(sh?.[2]) ? sh[2] : 40;
      if (Math.abs(p.x - vx) < w / 2 + 12 && Math.abs(p.y - vy) < h / 2 + 12) owners[c.getState_Designator()] = [Math.round(c.getState_X()), Math.round(c.getState_Y())];
    }
  }
}
out.owners = owners;
// spread: shift each owner +50y
for (const [d, [cx, cy]] of Object.entries(owners)) {
  const c = (comps || []).find(x => x.getState_Designator() === d);
  try { await eda.pcb_PrimitiveComponent.modify(c.getState_PrimitiveId(), { y: cy + 50 }); } catch (e) {}
}
// delete lines/vias in the overlap zone so the router rebuilds them
const lines = await eda.pcb_PrimitiveLine.getAll();
const delL = (lines || []).filter(l => (l.startX > 2000 && l.startX < 2700 && l.startY > 1600 && l.startY < 1900) || (l.endX > 2000 && l.endX < 2700 && l.endY > 1600 && l.endY < 1900)).map(l => l.primitiveId);
if (delL.length) await eda.pcb_PrimitiveLine.delete(delL);
const vias = await eda.pcb_PrimitiveVia.getAll();
const delV = (vias || []).filter(v => v.x > 2000 && v.x < 2700 && v.y > 1600 && v.y < 1900).map(v => v.primitiveId);
if (delV.length) await eda.pcb_PrimitiveVia.delete(delV);
out.zoneDel = { lines: delL.length, vias: delV.length };
// try disable island preservation on the L15 pour, then rebuild
const pours = await eda.pcb_PrimitivePour.getAll();
try { await eda.pcb_PrimitivePour.modify((pours || [])[0].getState_PrimitiveId(), { preserveSilos: false }); out.silos = 'modified'; } catch (e) { out.silos = 'ERR ' + e.message; }
try { await eda.pcb_PrimitivePour.rebuildAllCopperRegions(); } catch (e) {}
await eda.pcb_Document.save();
return out;
