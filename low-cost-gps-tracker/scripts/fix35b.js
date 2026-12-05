const tab = await eda.dmt_EditorControl.openDocument('77cc17c5bb230893').catch(() => null);
if (tab) await eda.dmt_EditorControl.waitForDocumentReady(tab);
const out = {};
// 1) Remove the two manual PMID tracks that cut through pad rows
await eda.pcb_PrimitiveLine.delete(['58b1a113e31999f6', '5a78c87f54fa52cf']);
out.pmidDeleted = true;
// 2) Re-route PMID on inner layer 2 (L16): stubs + 2 vias + inner track
try {
  await eda.pcb_PrimitiveLine.create('PMID', 1, 2189, 1413, 2189, 1490, 12);
  await eda.pcb_PrimitiveVia.create('PMID', 2189, 1490, 12, 24);
  await eda.pcb_PrimitiveLine.create('PMID', 16, 2189, 1490, 2538, 1490, 12);
  await eda.pcb_PrimitiveVia.create('PMID', 2538, 1490, 12, 24);
  await eda.pcb_PrimitiveLine.create('PMID', 1, 2538, 1490, 2538, 1557, 12);
  out.pmid = 'rerouted on L16';
} catch (e) { out.pmid = 'ERR ' + e.message; }
// 3) Find the unconnected stub near (2453,1376) and its net
const lines = await eda.pcb_PrimitiveLine.getAll();
let stubNet = 'GND', stubEnd = null;
for (const l of lines || []) {
  const p = l.getState_Polyline ? l.getState_Polyline() : l.polyline;
  if (!p || p.length < 2) continue;
  const ends = [[p[0], p[1]], [p[p.length - 2], p[p.length - 1]]];
  for (const [ex, ey] of ends) if (Math.abs(ex - 2453) < 8 && Math.abs(ey - 1376) < 8) { stubNet = l.getState_Net ? l.getState_Net() : l.net; stubEnd = [ex, ey]; }
}
// connect stub to the unconnected pad at (2546,1327)
try {
  if (stubEnd) {
    await eda.pcb_PrimitiveLine.create(stubNet, 1, stubEnd[0], stubEnd[1], 2546, 1376, 10);
    await eda.pcb_PrimitiveLine.create(stubNet, 1, 2546, 1376, 2546, 1327, 10);
  }
  out.stub = stubNet + '@' + stubEnd;
} catch (e) { out.stub = 'ERR ' + e.message; }
// 4) ANT2 stub: delete my dead via at (1300,380); extend the stub at (1232,411) down and via into bottom pour (y>420)
const vias = await eda.pcb_PrimitiveVia.getAll();
const dead = (vias || []).filter(v => { const x = v.getState_X(), y = v.getState_Y(); return (Math.abs(x - 1300) < 5 && Math.abs(y - 380) < 5) || (Math.abs(x - 2480) < 5 && Math.abs(y - 1120) < 5); }).map(v => v.getState_PrimitiveId());
if (dead.length) await eda.pcb_PrimitiveVia.delete(dead);
try {
  await eda.pcb_PrimitiveLine.create('GND', 1, 1232, 411, 1232, 450, 12);
  await eda.pcb_PrimitiveVia.create('GND', 1232, 460, 12, 24);
  out.ant2 = 'extended+via';
} catch (e) { out.ant2 = 'ERR ' + e.message; }
// 5) ANT1 GND pad (2626,960): top track to (2400,960), down to (2400,1260), via into pour (y>1220 reaches bottom pour)
try {
  await eda.pcb_PrimitiveLine.create('GND', 1, 2626, 960, 2400, 960, 12);
  await eda.pcb_PrimitiveLine.create('GND', 1, 2400, 960, 2400, 1260, 12);
  await eda.pcb_PrimitiveVia.create('GND', 2400, 1260, 12, 24);
  out.ant1 = 'routed+via';
} catch (e) { out.ant1 = 'ERR ' + e.message; }
try { await eda.pcb_PrimitivePour.rebuildAllCopperRegions(); } catch (e) {}
await eda.pcb_Document.save();
const r = await eda.pcb_Drc.checkDetailed({ includeGroups: false }).catch(e => ({ err: e.message }));
const grp = {};
for (const v of r.violations || []) { const k = v.ruleName + '|' + v.errorType; grp[k] = (grp[k] || 0) + 1; }
out.drc = { state: r.state, total: r.totalCount, groups: grp };
return out;
