const tab = await eda.dmt_EditorControl.openDocument('77cc17c5bb230893').catch(() => null);
if (tab) await eda.dmt_EditorControl.waitForDocumentReady(tab);
const pads = (await eda.pcb_PrimitivePad.getAll()) || [];
const r = await eda.pcb_Drc.checkDetailed({ includeGroups: false }).catch(e => ({ err: e.message }));
const violations = r.violations || [];
function round(n) { return Math.round((n || 0) * 10) / 10; }
function nearestPad(pos, layerIds) {
  if (!pos) return null;
  let best = null;
  for (const p of pads) {
    if (!p.net) continue;
    if (Array.isArray(layerIds) && layerIds.length && !layerIds.includes(p.layer) && p.layer !== 12) continue;
    const d = Math.hypot((p.x || 0) - pos.x, (p.y || 0) - pos.y);
    if (!best || d < best.d) best = { d, net: p.net, x: p.x, y: p.y, layer: p.layer, padNumber: p.padNumber };
  }
  return best && best.d <= 12 ? best : null;
}
const noConn = violations.filter(x => /No Connection/i.test((x.ruleName || '') + (x.errorType || '')));
const rows = [];
for (const v of noConn) {
  const hit = nearestPad(v.position, v.layerIds);
  rows.push({
    net: hit?.net || '?',
    pad: hit ? `${hit.net}#${hit.padNumber}` : null,
    pos: v.position ? { x: round(v.position.x), y: round(v.position.y) } : null,
    layerIds: v.layerIds,
    obj: [v.obj1Type, v.obj2Type],
    distance: hit ? round(hit.d) : null,
  });
}
const byNet = {};
for (const x of rows) {
  if (!byNet[x.net]) byNet[x.net] = { count: 0, positions: [] };
  byNet[x.net].count++;
  if (byNet[x.net].positions.length < 8) byNet[x.net].positions.push(x.pos);
}
return {
  total: noConn.length,
  byNet: Object.fromEntries(Object.entries(byNet).sort((a, b) => b[1].count - a[1].count)),
  rows: rows.slice(0, 120),
};
