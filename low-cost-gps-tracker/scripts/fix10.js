const tab = await eda.dmt_EditorControl.openDocument('77cc17c5bb230893').catch(() => null);
if (tab) await eda.dmt_EditorControl.waitForDocumentReady(tab);
const out = {};
const lines = await eda.pcb_PrimitiveLine.getAll();
// 1) Jog my L16 PMID track around the via at 2235,1448
const l16 = (lines || []).filter(l => l.net === 'PMID' && l.layer === 16).map(l => l.primitiveId);
if (l16.length) await eda.pcb_PrimitiveLine.delete(l16);
try {
  await eda.pcb_PrimitiveLine.create('PMID', 16, 2189, 1448, 2189, 1475, 10);
  await eda.pcb_PrimitiveLine.create('PMID', 16, 2189, 1475, 2538, 1475, 10);
  await eda.pcb_PrimitiveLine.create('PMID', 16, 2538, 1475, 2538, 1448, 10);
  out.jog = 'ok';
} catch (e) { out.jog = 'ERR ' + e.message; }
// 2) REGN pad U7.22 @2208,1413: find REGN copper and bridge to it
const regn = (lines || []).filter(l => l.net === 'REGN').map(l => ({ x1: Math.round(l.startX), y1: Math.round(l.startY), x2: Math.round(l.endX), y2: Math.round(l.endY), layer: l.layer }));
out.regnLines = regn;
const regnPads = [];
const comps = await eda.pcb_PrimitiveComponent.getAll();
for (const c of comps || []) {
  const pins = await eda.pcb_PrimitiveComponent.getAllPinsByPrimitiveId(c.getState_PrimitiveId());
  for (const p of pins || []) if ((p.getState_Net ? p.getState_Net() : p.net) === 'REGN') regnPads.push(c.getState_Designator() + '.' + p.padNumber + '@' + Math.round(p.x) + ',' + Math.round(p.y) + 'L' + p.layer);
}
out.regnPads = regnPads;
// pick nearest REGN object to (2208,1413)
const pts = [];
for (const l of regn) { pts.push([l.x1, l.y1], [l.x2, l.y2]); }
for (const p of regnPads) { const m = p.match(/@(\d+),(\d+)/); if (m) pts.push([+m[1], +m[2]]); }
let best = null, bd = 1e9;
for (const [x, y] of pts) { const d = Math.hypot(x - 2208, y - 1413); if (d < bd && d > 1) { bd = d; best = [x, y]; } }
if (best) {
  try { await eda.pcb_PrimitiveLine.create('REGN', 1, 2208, 1413, best[0], best[1], 8); out.regnFix = 'to ' + best; }
  catch (e) { out.regnFix = 'ERR ' + e.message; }
} else out.regnFix = 'no target';
// 3) Floating L2 stub @1787,1572: delete it
const stub = (lines || []).filter(l => (Math.abs(l.startX - 1787) < 20 && Math.abs(l.startY - 1572) < 20) || (Math.abs(l.endX - 1787) < 20 && Math.abs(l.endY - 1572) < 20)).map(l => l.primitiveId);
if (stub.length) await eda.pcb_PrimitiveLine.delete(stub);
out.stubDel = stub.length;
// 4) Islands: stitch a GND via into each island center; if a GND track crosses there on another layer it links
for (const [x, y] of [[918, 631], [984, 571], [1932, 1231], [1932, 1370], [2115, 1366], [2115, 1254]]) {
  try { await eda.pcb_PrimitiveVia.create('GND', x, y, 12, 24); } catch (e) {}
}
try { await eda.pcb_PrimitivePour.rebuildAllCopperRegions(); } catch (e) {}
await eda.pcb_Document.save();
const r = await eda.pcb_Drc.checkDetailed({ includeGroups: false }).catch(e => ({ err: e.message }));
out.drc = { total: r.totalCount, items: (r.violations || []).slice(0, 15).map(v => `${v.ruleName}|${v.errorType}|L${v.layerIds}|@${Math.round(v.position.x)},${Math.round(v.position.y)}|${v.obj1Type}-${v.obj2Type}`) };
return out;
