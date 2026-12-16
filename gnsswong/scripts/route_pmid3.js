const tab = await eda.dmt_EditorControl.openDocument('77cc17c5bb230893').catch(() => null);
if (tab) await eda.dmt_EditorControl.waitForDocumentReady(tab);
const out = {};
const lines = (await eda.pcb_PrimitiveLine.getAll()) || [];

// 1) delete old L16 PMID route
const oldPmid = lines.filter(l => l.net === 'PMID');
if (oldPmid.length) await eda.pcb_PrimitiveLine.delete(oldPmid.map(l => l.primitiveId));
out.pmidDeleted = oldPmid.length;

// 2) delete unnecessary via at (2475,852)
const vias = (await eda.pcb_PrimitiveVia.getAll()) || [];
const v852 = vias.filter(v => v.net === 'PMID' && Math.abs(v.x - 2475) < 2 && Math.abs(v.y - 852) < 2);
if (v852.length) await eda.pcb_PrimitiveVia.delete(v852.map(v => v.primitiveId));
out.viaDeleted = v852.length;

// 3) move VSYS vertical x2347 -> x2351 (4mil east): modify segments touching x2347 y1106-1244
const vseg = lines.filter(l => l.net === 'VSYS' && l.layer === 2 &&
  ((Math.abs(l.startX - 2346.9) < 1.5 || Math.abs(l.endX - 2346.9) < 1.5)));
out.vsysSegs = vseg.map(l => ({ id: l.primitiveId, x1: +l.startX.toFixed(1), y1: +l.startY.toFixed(1), x2: +l.endX.toFixed(1), y2: +l.endY.toFixed(1), w: l.width }));
// nudge any coordinate that equals ~2346.9 to 2351
for (const l of vseg) {
  const nx1 = Math.abs(l.startX - 2346.9) < 1.5 ? 2351 : l.startX;
  const nx2 = Math.abs(l.endX - 2346.9) < 1.5 ? 2351 : l.endX;
  try {
    if (l.setState_x !== undefined) {
      await l.setState_x(0); // noop probe - will replace below
    }
  } catch (e) {}
  // use modify API instead
  try {
    await eda.pcb_PrimitiveLine.modify(l.primitiveId, { startX: nx1, endX: nx2, startY: l.startY, endY: l.endY });
    out['mod_' + l.primitiveId.slice(0, 8)] = 'ok';
  } catch (e) {
    out['mod_' + l.primitiveId.slice(0, 8)] = 'ERR ' + e.message.slice(0, 50);
  }
}
return out;
