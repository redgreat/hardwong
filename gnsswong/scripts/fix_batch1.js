const tab = await eda.dmt_EditorControl.openDocument('77cc17c5bb230893').catch(() => null);
if (tab) await eda.dmt_EditorControl.waitForDocumentReady(tab);
const out = {};
const lines = (await eda.pcb_PrimitiveLine.getAll()) || [];
const vias = (await eda.pcb_PrimitiveVia.getAll()) || [];

// 1) revert +3V3 via to (2313.4, 1137.5)
const v3 = vias.find(v => v.net === '+3V3' && Math.abs(v.x - 2298) < 2 && Math.abs(v.y - 1145) < 2);
if (v3) {
  await eda.pcb_PrimitiveVia.modify(v3.primitiveId, { x: 2313.4, y: 1137.5 });
  for (const l of lines.filter(x => x.net === '+3V3' && (Math.abs(x.startX - 2298) < 2 && Math.abs(x.startY - 1145) < 2 || Math.abs(x.endX - 2298) < 2 && Math.abs(x.endY - 1145) < 2))) {
    const nx1 = Math.abs(l.startX - 2298) < 2 && Math.abs(l.startY - 1145) < 2 ? 2313.4 : l.startX;
    const ny1 = Math.abs(l.startX - 2298) < 2 && Math.abs(l.startY - 1145) < 2 ? 1137.5 : l.startY;
    const nx2 = Math.abs(l.endX - 2298) < 2 && Math.abs(l.endY - 1145) < 2 ? 2313.4 : l.endX;
    const ny2 = Math.abs(l.endX - 2298) < 2 && Math.abs(l.endY - 1145) < 2 ? 1137.5 : l.endY;
    await eda.pcb_PrimitiveLine.modify(l.primitiveId, { startX: nx1, startY: ny1, endX: nx2, endY: ny2 });
  }
  out.v3reverted = true;
}

// 2) move GND stitch via (2380,1155) -> (2380,1185)
const gnd = vias.find(v => v.net === 'GND' && Math.abs(v.x - 2380.3) < 2 && Math.abs(v.y - 1155.2) < 2);
if (gnd) { await eda.pcb_PrimitiveVia.modify(gnd.primitiveId, { x: 2380, y: 1185 }); out.gndMoved = true; }

// 3) VSYS: diagonal -> (2382.3,1106)-(2360.6,1141); vertical x2360.6 y1141->1246; delete small bottom diagonal
const vlines = lines.filter(l => l.net === 'VSYS' && l.layer === 2 && Math.max(l.startY, l.endY) > 1100 && Math.min(l.startY, l.endY) < 1250);
out.vlines = vlines.map(l => ({ id: l.primitiveId.slice(0, 8), x1: +l.startX.toFixed(0), y1: +l.startY.toFixed(0), x2: +l.endX.toFixed(0), y2: +l.endY.toFixed(0) }));
for (const l of vlines) {
  // diagonal (2382,1106)->(2351,1141)
  if (Math.abs(l.startX - 2382.3) < 1.5 && Math.abs(l.startY - 1106) < 2) {
    await eda.pcb_PrimitiveLine.modify(l.primitiveId, { endX: 2360.6, endY: 1141.4 });
    out.vDiagDone = true;
  }
  // vertical x2351 -> x2360.6, extend end to y1246 (into the via zone with overlap)
  else if (Math.abs(l.startX - 2351) < 1.5 && Math.abs(l.endX - 2351) < 1.5) {
    await eda.pcb_PrimitiveLine.modify(l.primitiveId, { startX: 2360.6, endX: 2360.6, endY: 1246 });
    out.vVertDone = true;
  }
  // small bottom diagonal (2351,1230)-(2360.6,1243.8) -> delete
  else if (Math.abs(l.startX - 2351) < 1.5 && Math.abs(l.startY - 1230) < 2) {
    await eda.pcb_PrimitiveLine.delete([l.primitiveId]);
    out.vSmallDel = true;
  }
}
return out;
