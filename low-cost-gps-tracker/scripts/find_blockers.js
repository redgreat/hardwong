const tab = await eda.dmt_EditorControl.openDocument('77cc17c5bb230893').catch(() => null);
if (tab) await eda.dmt_EditorControl.waitForDocumentReady(tab);
const comps = await eda.pcb_PrimitiveComponent.getAll();
const hits = {};
for (const c of comps || []) {
  const pins = await eda.pcb_PrimitiveComponent.getAllPinsByPrimitiveId(c.getState_PrimitiveId());
  for (const p of pins || []) {
    // blocking pads: in the corridors below U7.23 (2189,1413) and C3.1 (2538,1557)
    for (const [nx, ny] of [[2189, 1447], [2538, 1470], [2538, 1500], [2189, 1460]]) {
      const sh = p.pad;
      const w = Number.isFinite(sh?.[1]) ? sh[1] : 40, h = Number.isFinite(sh?.[2]) ? sh[2] : 40;
      if (Math.abs(p.x - nx) < w / 2 + 30 && Math.abs(p.y - ny) < h / 2 + 30) hits[c.getState_Designator() + '.' + p.padNumber] = Math.round(p.x) + ',' + Math.round(p.y) + ' net=' + (p.net ?? '');
    }
  }
}
return hits;
