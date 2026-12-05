const tab = await eda.dmt_EditorControl.openDocument('77cc17c5bb230893').catch(() => null);
if (tab) await eda.dmt_EditorControl.waitForDocumentReady(tab);
const out = {};
const at = (v, x, y, d) => Math.abs(v.getState_X() - x) < d && Math.abs(v.getState_Y() - y) < d;
// 1) Remove ALL my manual additions: every line/via I created sits at known coords
const lines = await eda.pcb_PrimitiveLine.getAll();
const mine = (lines || []).filter(l => {
  const p = l.getState_Polyline ? l.getState_Polyline() : l.polyline;
  if (!p || p.length < 4) return false;
  const segs = [];
  for (let i = 0; i + 3 < p.length; i += 2) segs.push([p[i], p[i + 1], p[i + 2], p[i + 3]]);
  const bad = [
    [2189, 1413, 2189, 1490], [2538, 1490, 2538, 1557], [1232, 411, 1232, 450],
    [2626, 960, 2400, 960], [2400, 960, 2400, 1260],
  ];
  const onL16 = (l.getState_Layer ? l.getState_Layer() : l.layer) === 16 && (l.getState_Net ? l.getState_Net() : l.net) === 'PMID';
  return onL16 || segs.some(s => bad.some(b => Math.abs(s[0] - b[0]) < 3 && Math.abs(s[1] - b[1]) < 3 && Math.abs(s[2] - b[2]) < 3 && Math.abs(s[3] - b[3]) < 3));
}).map(l => l.getState_PrimitiveId());
if (mine.length) await eda.pcb_PrimitiveLine.delete(mine);
const vias = await eda.pcb_PrimitiveVia.getAll();
const myViaIds = (vias || []).filter(v => at(v, 2189, 1490, 4) || at(v, 2538, 1490, 4) || at(v, 1232, 460, 4) || at(v, 2400, 1260, 4)).map(v => v.getState_PrimitiveId());
if (myViaIds.length) await eda.pcb_PrimitiveVia.delete(myViaIds);
out.deleted = { lines: mine.length, vias: myViaIds.length };

// 2) PMID: via-in-pad at both ends + bottom-layer track
try {
  await eda.pcb_PrimitiveVia.create('PMID', 2189, 1413, 10, 20);
  await eda.pcb_PrimitiveVia.create('PMID', 2538, 1557, 10, 20);
  await eda.pcb_PrimitiveLine.create('PMID', 2, 2189, 1413, 2538, 1413, 12);
  await eda.pcb_PrimitiveLine.create('PMID', 2, 2538, 1413, 2538, 1557, 12);
  out.pmid = 'via-in-pad + L2';
} catch (e) { out.pmid = 'ERR ' + e.message; }

// 3) ANT1 GND pad (2626,960): down the right edge to y>1220 where bottom pour exists
try {
  await eda.pcb_PrimitiveLine.create('GND', 1, 2626, 960, 2626, 1240, 10);
  await eda.pcb_PrimitiveVia.create('GND', 2626, 1250, 12, 24);
  out.ant1 = 'ok';
} catch (e) { out.ant1 = 'ERR ' + e.message; }

// 4) ANT2 stub at (1232,411): check what sits at ~1232,463; if a GND via exists, extend stub to it
let nearVia = null;
for (const v of vias || []) { const x = v.getState_X(), y = v.getState_Y(); if (Math.abs(x - 1232) < 10 && y > 420 && y < 500) nearVia = { x, y, net: v.getState_Net ? v.getState_Net() : v.net }; }
try {
  if (nearVia && nearVia.net === 'GND') {
    await eda.pcb_PrimitiveLine.create('GND', 1, 1232, 411, 1232, Math.round(nearVia.y), 10);
    out.ant2 = 'joined existing via ' + JSON.stringify(nearVia);
  } else {
    await eda.pcb_PrimitiveLine.create('GND', 1, 1232, 411, 1232, 470, 10);
    await eda.pcb_PrimitiveVia.create('GND', 1232, 480, 12, 24);
    out.ant2 = 'new via; near=' + JSON.stringify(nearVia);
  }
} catch (e) { out.ant2 = 'ERR ' + e.message; }

// 5) Stub at (2453,1376) + pad at (2546,1327): find stub's net
const lines2 = await eda.pcb_PrimitiveLine.getAll();
let stubNet = null;
for (const l of lines2 || []) {
  const p = l.getState_Polyline ? l.getState_Polyline() : l.polyline;
  if (!p || p.length < 4) continue;
  for (let i = 0; i + 3 < p.length; i += 2) {
    if (Math.abs(p[i] - 2453) < 10 && Math.abs(p[i + 1] - 1376) < 10) stubNet = l.getState_Net ? l.getState_Net() : l.net;
    if (Math.abs(p[i + 2] - 2453) < 10 && Math.abs(p[i + 3] - 1376) < 10) stubNet = l.getState_Net ? l.getState_Net() : l.net;
  }
}
try {
  if (stubNet === 'GND') { await eda.pcb_PrimitiveVia.create('GND', 2546, 1327, 12, 24); await eda.pcb_PrimitiveVia.create('GND', 2453, 1386, 12, 24); out.stub = 'GND vias to pour'; }
  else if (stubNet) { await eda.pcb_PrimitiveLine.create(stubNet, 1, 2453, 1376, 2546, 1376, 8); await eda.pcb_PrimitiveLine.create(stubNet, 1, 2546, 1376, 2546, 1327, 8); out.stub = stubNet + ' routed'; }
  else out.stub = 'not found';
} catch (e) { out.stub = 'ERR ' + e.message; }

// 6) Recreate bottom pour WITHOUT preserveSilos (correct arg order kills the 5 islands)
const pours = await eda.pcb_PrimitivePour.getAll();
const pIds = (pours || []).map(p => p.getState_PrimitiveId());
if (pIds.length) await eda.pcb_PrimitivePour.delete(pIds);
const top = 480, W = 2700, H = 1950;
const poly = eda.pcb_MathPolygon.createPolygon([0, top, 'L', W - 420, top, W - 420, 1220, W, 1220, W, H, 0, H, 0, top]);
await eda.pcb_PrimitivePour.create('GND', 2, poly, 'solid', false, 'GND', 0, 10, false);
try { await eda.pcb_PrimitivePour.rebuildAllCopperRegions(); } catch (e) {}
await eda.pcb_Document.save();
const r = await eda.pcb_Drc.checkDetailed({ includeGroups: false }).catch(e => ({ err: e.message }));
const grp = {};
for (const v of r.violations || []) { const k = v.ruleName + '|' + v.errorType; grp[k] = (grp[k] || 0) + 1; }
out.drc = { total: r.totalCount, groups: grp };
return out;
