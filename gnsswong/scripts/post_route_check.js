const tab = await eda.dmt_EditorControl.openDocument('77cc17c5bb230893').catch(() => null);
if (tab) await eda.dmt_EditorControl.waitForDocumentReady(tab);

const comps = (await eda.pcb_PrimitiveComponent.getAll()) || [];
const lines = (await eda.pcb_PrimitiveLine.getAll()) || [];
const vias = (await eda.pcb_PrimitiveVia.getAll()) || [];
const pads = (await eda.pcb_PrimitivePad.getAll()) || [];
const pours = (await eda.pcb_PrimitivePour.getAll()) || [];
const regions = (await eda.pcb_PrimitiveRegion.getAll()) || [];
let poured = [];
try { poured = (await eda.pcb_PrimitivePoured.getAll()) || []; } catch (e) {}

const r = await eda.pcb_Drc.checkDetailed({ includeGroups: false }).catch(e => ({ err: e.message }));
const violations = r.violations || [];
const byRule = {};
for (const x of violations) {
  const k = (x.ruleName || '?') + '|' + (x.errorType || '?');
  byRule[k] = (byRule[k] || 0) + 1;
}
const noConnection = violations.filter(x => /No Connection/i.test((x.ruleName || '') + (x.errorType || '')));
const netlist = violations.filter(x => /Netlist|Import Changes/i.test((x.ruleName || '') + (x.errorType || '')));
const serious = violations.filter(x => !/No Connection|Import Changes|Netlist/i.test((x.ruleName || '') + (x.errorType || '')));

function round(n) { return Math.round((n || 0) * 10) / 10; }
function lengthOf(l) { return Math.hypot((l.endX || 0) - (l.startX || 0), (l.endY || 0) - (l.startY || 0)); }
function layerCounts(items) {
  const out = {};
  for (const x of items) out[x.layer] = (out[x.layer] || 0) + 1;
  return out;
}
function bboxPts(pts) {
  if (!pts.length) return null;
  const xs = pts.map(p => p.x), ys = pts.map(p => p.y);
  return { xmin: round(Math.min(...xs)), ymin: round(Math.min(...ys)), xmax: round(Math.max(...xs)), ymax: round(Math.max(...ys)) };
}
function padRadius(p) {
  const nums = Array.isArray(p.pad) ? p.pad.slice(1).map(Number).filter(Number.isFinite) : [];
  return Math.max(8, ...(nums.length ? nums.map(n => n / 2) : [8])) + 2;
}
function endpointKey(net, x, y) { return net + '|' + Math.round(x * 10) / 10 + '|' + Math.round(y * 10) / 10; }

const allNets = [...new Set(pads.map(p => p.net).filter(Boolean))].sort();
const netStats = {};
const dangling = [];
for (const net of allNets) {
  const nl = lines.filter(l => l.net === net);
  const nv = vias.filter(v => v.net === net);
  const np = pads.filter(p => p.net === net);
  const len = nl.reduce((s, l) => s + lengthOf(l), 0);
  const endpoints = new Map();
  for (const l of nl) {
    for (const [x, y] of [[l.startX, l.startY], [l.endX, l.endY]]) {
      const k = endpointKey(net, x, y);
      if (!endpoints.has(k)) endpoints.set(k, { x, y, count: 0, layer: l.layer });
      endpoints.get(k).count++;
    }
  }
  let openEnds = 0;
  for (const e of endpoints.values()) {
    const padHit = np.some(p => (p.layer === e.layer || p.layer === 12) && Math.hypot((p.x || 0) - e.x, (p.y || 0) - e.y) <= padRadius(p));
    const viaHit = nv.some(v => Math.hypot((v.x || 0) - e.x, (v.y || 0) - e.y) <= Math.max(8, (v.diameter || 24) / 2 + 2));
    if (e.count < 2 && !padHit && !viaHit) {
      openEnds++;
      if (dangling.length < 40) dangling.push({ net, x: round(e.x), y: round(e.y), layer: e.layer });
    }
  }
  const xs = nl.flatMap(l => [l.startX, l.endX]);
  const ys = nl.flatMap(l => [l.startY, l.endY]);
  netStats[net] = {
    pins: np.length,
    pinLayers: [...new Set(np.map(p => p.layer))].sort(),
    lines: nl.length,
    vias: nv.length,
    lengthMil: round(len),
    layers: layerCounts(nl),
    openEnds,
    bbox: nl.length ? { xmin: round(Math.min(...xs)), ymin: round(Math.min(...ys)), xmax: round(Math.max(...xs)), ymax: round(Math.max(...ys)) } : null,
  };
}

const criticalNames = ['BTST', 'SW', 'GNSS_RF', 'ANT4G', 'USB_DM', 'USB_DP', 'VBUS', 'VBAT', 'VSYS', '+3V3', '+3V3_GNSS', 'GND'];
const critical = {};
for (const n of criticalNames) if (netStats[n]) critical[n] = netStats[n];

const longestLines = lines.slice().sort((a, b) => lengthOf(b) - lengthOf(a)).slice(0, 15).map(l => ({
  net: l.net,
  layer: l.layer,
  len: round(lengthOf(l)),
  from: [round(l.startX), round(l.startY)],
  to: [round(l.endX), round(l.endY)],
  width: round(l.lineWidth),
}));

return {
  counts: {
    comps: comps.length,
    top: comps.filter(c => c.layer === 1).length,
    bottom: comps.filter(c => c.layer === 2).length,
    lines: lines.length,
    vias: vias.length,
    pours: pours.length,
    poured: poured.length,
    regions: regions.length,
    pads: pads.length,
    nets: allNets.length,
  },
  drc: {
    total: r.totalCount ?? r.total ?? null,
    returned: violations.length,
    byRule,
    noConnection: noConnection.length,
    netlist: netlist.length,
    seriousCount: serious.length,
    samples: violations.slice(0, 30).map(x => ({
      rule: x.ruleName,
      type: x.errorType,
      layerIds: x.layerIds,
      pos: x.position ? { x: round(x.position.x), y: round(x.position.y) } : null,
      obj: [x.obj1Type, x.obj2Type],
      explanation: String(x.explanation || x.message || '').slice(0, 180),
    })),
  },
  critical,
  danglingCount: dangling.length,
  danglingSample: dangling,
  longestLines,
  netStats,
};
