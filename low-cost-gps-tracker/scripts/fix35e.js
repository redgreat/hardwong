const tab = await eda.dmt_EditorControl.openDocument('77cc17c5bb230893').catch(() => null);
if (tab) await eda.dmt_EditorControl.waitForDocumentReady(tab);
const out = {};
const lines = await eda.pcb_PrimitiveLine.getAll();
const mid = l => [(l.startX + l.endX) / 2, (l.startY + l.endY) / 2];
// delete leftover manual lines: GND/PMID lines near my drawn corridors
const zones = [[2189, 1450], [2538, 1520], [1232, 430], [2500, 960], [2400, 1100]];
const del = (lines || []).filter(l => ['GND', 'PMID'].includes(l.net) && zones.some(([x, y]) => Math.abs(mid(l)[0] - x) < 25 && Math.abs(mid(l)[1] - y) < 25)).map(l => l.primitiveId);
if (del.length) await eda.pcb_PrimitiveLine.delete(del);
out.delLines = del.length;
// SW1.4 GND pad via-in-pad
try { await eda.pcb_PrimitiveVia.create('GND', 2546, 1327, 12, 24); out.sw1 = 'via ok'; } catch (e) { out.sw1 = 'ERR ' + e.message; }
// Islands: check pour fill regions class
let islands = 'n/a';
try {
  const reg = await eda.pcb_PrimitivePouredRegion.getAll();
  islands = (reg || []).map(r => ({ id: r.getState_PrimitiveId(), cx: Math.round(r.getState_Center ? r.getState_Center().x : 0), cy: Math.round(r.getState_Center ? r.getState_Center().y : 0) })).slice(0, 20);
} catch (e) { islands = 'ERR ' + e.message; }
out.regions = islands;
// Find the real stub near 2453,1376 now with proper fields
const stubLines = (lines || []).filter(l => Math.abs(l.startX - 2453) < 20 && Math.abs(l.startY - 1376) < 20 || Math.abs(l.endX - 2453) < 20 && Math.abs(l.endY - 1376) < 20).map(l => ({ net: l.net, x1: Math.round(l.startX), y1: Math.round(l.startY), x2: Math.round(l.endX), y2: Math.round(l.endY) }));
out.stub = stubLines;
const r = await eda.pcb_Drc.checkDetailed({ includeGroups: false }).catch(e => ({ err: e.message }));
const grp = {};
for (const v of r.violations || []) { const k = v.ruleName + '|' + v.errorType; grp[k] = (grp[k] || 0) + 1; }
out.drc = { total: r.totalCount, groups: grp };
return out;
