// Rebuild GND pours on top(1)/inner1(15)/bottom(2) with a notched polygon that
// excludes the 4G antenna strip x290-2260 y0-472 on every layer.
const tab = await eda.dmt_EditorControl.openDocument('77cc17c5bb230893').catch(() => null);
if (tab) await eda.dmt_EditorControl.waitForDocumentReady(tab);
const out = {};
// save current state first
await eda.pcb_Document.save();
out.preSaved = true;

// delete existing pours
const pours = (await eda.pcb_PrimitivePour.getAll()) || [];
const ids = pours.map(p => (p.getState_PrimitiveId ? p.getState_PrimitiveId() : p.primitiveId));
if (ids.length) await eda.pcb_PrimitivePour.delete(ids);
out.deleted = ids.length;

// concave polygon: full board 2650x2100 minus notch x290-2260 y0-472
const W = 2650, H = 2100;
const poly = eda.pcb_MathPolygon.createPolygon([
  0, 0, 'L',
  290, 0,
  290, 472,
  2260, 472,
  2260, 0,
  W, 0,
  W, H,
  0, H,
  0, 0,
]);
out.polyCreated = !!poly;
const created = [];
for (const layer of [1, 15, 2]) {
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
out.saved = true;
return out;
