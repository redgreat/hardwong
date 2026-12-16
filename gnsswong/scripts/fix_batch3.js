const tab = await eda.dmt_EditorControl.openDocument('77cc17c5bb230893').catch(() => null);
if (tab) await eda.dmt_EditorControl.waitForDocumentReady(tab);
const out = {};
const lines = (await eda.pcb_PrimitiveLine.getAll()) || [];
// delete redundant VSYS diagonal + tiny fragments
const junk = lines.filter(l => l.net === 'VSYS' && l.layer === 2 && l.primitiveId.startsWith('274e42af') ||
  l.net === 'VSYS' && l.layer === 2 && (l.primitiveId.startsWith('44063909') || l.primitiveId.startsWith('b8af746a')));
if (junk.length) await eda.pcb_PrimitiveLine.delete(junk.map(l => l.primitiveId));
out.junkDel = junk.length;

// transition via slant: descent end (2335,1280) then diagonal to (2328,1294); via at (2328,1288)
const descent = lines.find(l => l.net === 'PMID' && l.layer === 2 && Math.abs(l.startX - 2335) < 1 && Math.abs(l.endX - 2335) < 1);
if (descent) {
  await eda.pcb_PrimitiveLine.modify(descent.primitiveId, { endY: 1280 });
  out.descentShort = true;
}
// via (2335,1288) -> move to (2328,1288)
const vias = (await eda.pcb_PrimitiveVia.getAll()) || [];
const tv = vias.find(v => v.net === 'PMID' && Math.abs(v.x - 2335) < 1.5 && Math.abs(v.y - 1288) < 1.5);
if (tv) { await eda.pcb_PrimitiveVia.modify(tv.primitiveId, { x: 2328, y: 1288 }); out.viaMoved = true; }
// connecting diagonal on L2 (2335,1280)->(2328,1294) passes through via with overlap
try { await eda.pcb_PrimitiveLine.create('PMID', 2, 2335, 1280, 2328, 1294, 6); out.jog = 1; } catch (e) { out.jog = e.message.slice(0, 40); }
// L16 eastward diagonal start adjust to overshoot the via: currently starts (2329,1282) — repoint to (2322,1282)-(2365,1315)-ish: keep existing diagonal but move its start to west of via
const diag = lines.find(l => l.net === 'PMID' && l.layer === 16 && Math.abs(l.startY - 1282) < 3);
if (diag) {
  await eda.pcb_PrimitiveLine.modify(diag.primitiveId, { startX: 2323, startY: 1283 });
  out.diagFixed = true;
}
// delete GND stitch via (redundant, constantly conflicting)
const gv = vias.find(v => v.net === 'GND' && Math.abs(v.x - 2380) < 2 && Math.abs(v.y - 1215) < 2);
if (gv) { await eda.pcb_PrimitiveVia.delete([gv.primitiveId]); out.gndViaDel = true; }

try { await eda.pcb_PrimitivePour.rebuildAllCopperRegions(); } catch (e) {}
await eda.pcb_Document.save();
const r = await eda.pcb_Drc.checkDetailed({ includeGroups: false }).catch(e => ({ err: e.message }));
out.total = r.totalCount;
out.noConn = (r.violations || []).filter(v => /No Connection/i.test(v.errorType || '')).map(v => `@${Math.round(v.position.x)},${Math.round(v.position.y)}`);
out.viol = (r.violations || []).filter(v => !/No Connection|Track Error|Via Size|Differential/i.test(v.errorType || '')).map(v => `${v.errorType}|@${Math.round(v.position.x)},${Math.round(v.position.y)}`);
return out;
