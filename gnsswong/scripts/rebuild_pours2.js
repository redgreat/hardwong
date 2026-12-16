// Rebuild GND pours on layers 1/2/15/16 with 4G-keepout notch; delete the U1-pad hack region first.
const tab = await eda.dmt_EditorControl.openDocument('77cc17c5bb230893').catch(() => null);
if (tab) await eda.dmt_EditorControl.waitForDocumentReady(tab);
const out = {};
await eda.pcb_Document.save();

// 1) delete the L1-only keepout region over U1's polygon GND pad (was an autorouter hack)
const regs = (await eda.pcb_PrimitiveRegion.getAll()) || [];
const hack = regs.filter(r => r.layer === 1);
if (hack.length) {
  const ids = hack.map(r => r.primitiveId);
  await eda.pcb_PrimitiveRegion.delete(ids);
  out.regionsDeleted = ids;
}

// 2) delete existing pours
const pours = (await eda.pcb_PrimitivePour.getAll()) || [];
const ids = pours.map(p => (p.getState_PrimitiveId ? p.getState_PrimitiveId() : p.primitiveId));
if (ids.length) await eda.pcb_PrimitivePour.delete(ids);
out.deleted = ids.length;

// 3) concave polygon: full board minus 4G notch x290-2260 y0-472
const W = 2650, H = 2100;
const poly = eda.pcb_MathPolygon.createPolygon([
  0, 0, 'L', 290, 0, 290, 472, 2260, 472, 2260, 0, W, 0, W, H, 0, H, 0, 0,
]);
const created = [];
for (const layer of [1, 15, 16, 2]) {
  try {
    const p = await eda.pcb_PrimitivePour.create('GND', layer, poly, 'solid', false, 'GND', 0, 10, false);
    created.push({ layer, ok: true, id: p && (p.primitiveId || p.id) });
  } catch (e) {
    created.push({ layer, ok: false, err: e.message });
  }
}
out.created = created;
try { await eda.pcb_PrimitivePour.rebuildAllCopperRegions(); out.rebuilt = true; } catch (e) { out.rebuilt = 'ERR ' + e.message; }
await eda.pcb_Document.save();
return out;
