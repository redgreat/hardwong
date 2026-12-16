const clone = x => JSON.parse(JSON.stringify(x));
const tab = await eda.dmt_EditorControl.openDocument('77cc17c5bb230893').catch(() => null);
if (tab) await eda.dmt_EditorControl.waitForDocumentReady(tab);

function upsertTrackRule(cfg, name, minValue, defaultValue, maxValue) {
  const base = cfg.Physics.Track.copperThickness1oz;
  const r = cfg.Physics.Track[name] ? clone(cfg.Physics.Track[name]) : clone(base);
  r.editName = name;
  r.unit = 'mm';
  r.isSetDefault = false;
  if (!r.form) r.form = clone(base.form);
  if (!r.form.data) r.form.data = {};
  if (!r.form.data['1']) r.form.data['1'] = {};
  r.form.data['1'].minValue = minValue;
  r.form.data['1'].defaultValue = defaultValue;
  r.form.data['1'].maxValue = maxValue;
  cfg.Physics.Track[name] = r;
}

const current = await eda.pcb_Drc.getCurrentRuleConfiguration();
if (!current?.config?.Physics?.Track?.copperThickness1oz) throw new Error('current rule configuration is missing Physics.Track');
const cfg = clone(current.config);
upsertTrackRule(cfg, 'POWER_TRUNK_30MIL', 0.254, 0.762, 2.54);
upsertTrackRule(cfg, 'POWER_SW_20MIL', 0.203, 0.508, 2.54);
upsertTrackRule(cfg, 'RF_50R_14MIL', 0.3048, 0.3556, 0.4064);
const writeCfg = await eda.pcb_Drc.overwriteCurrentRuleConfiguration(cfg);
if (!writeCfg) throw new Error('overwriteCurrentRuleConfiguration returned false');

const assignments = new Map();
for (const n of ['VBUS', 'VBAT', 'VSYS', 'V4G']) assignments.set(n, 'POWER_TRUNK_30MIL');
for (const n of ['SW', 'PMID', 'REGN', 'L_BB1', 'L_BB2', '+3V3', '+3V3_GNSS']) assignments.set(n, 'POWER_SW_20MIL');
for (const n of ['GNSS_RF', 'ANT4G']) assignments.set(n, 'RF_50R_14MIL');

function applyAssignments(entry) {
  if (entry.type === 'net' && assignments.has(entry.name)) entry.Track = assignments.get(entry.name);
  if (Array.isArray(entry.sub)) for (const child of entry.sub) applyAssignments(child);
}
const netRules = await eda.pcb_Drc.getNetRules();
for (const entry of netRules) applyAssignments(entry);
const writeNetRules = await eda.pcb_Drc.overwriteNetRules(netRules);
if (!writeNetRules) throw new Error('overwriteNetRules returned false');

let usbPairAction = 'exists';
const pairsBefore = await eda.pcb_Drc.getAllDifferentialPairs().catch(() => []);
const usbExisting = (pairsBefore || []).find(p => p.positiveNet === 'USB_DP' || p.negativeNet === 'USB_DM' || p.name === 'USB');
if (!usbExisting) {
  const created = await eda.pcb_Drc.createDifferentialPair('USB', 'USB_DP', 'USB_DM');
  if (!created) throw new Error('createDifferentialPair(USB) returned false');
  usbPairAction = 'created';
} else if (usbExisting.positiveNet !== 'USB_DP' || usbExisting.negativeNet !== 'USB_DM') {
  throw new Error(`unexpected existing USB differential pair mapping: ${JSON.stringify(usbExisting)}`);
}

const readCfg = await eda.pcb_Drc.getCurrentRuleConfiguration();
const readNetRules = await eda.pcb_Drc.getNetRules();
const readPairs = await eda.pcb_Drc.getAllDifferentialPairs().catch(() => []);
function flattenRules(entries, out = []) {
  for (const e of entries || []) {
    if (e.type === 'net') out.push(e);
    if (Array.isArray(e.sub)) flattenRules(e.sub, out);
  }
  return out;
}
const flat = flattenRules(readNetRules);
const interesting = [...assignments.keys(), 'USB_DP', 'USB_DM'];
const netReadback = {};
for (const n of interesting) netReadback[n] = flat.find(x => x.name === n)?.Track ?? null;

const f = await eda.pcb_ManufactureData.getAutoRouteJsonFile('configured_rule_probe');
const obj = JSON.parse(await f.text());
const autoNets = {};
for (const n of interesting) autoNets[n] = obj.nets.find(x => x.net === n)?.trackWidth ?? null;

return {
  writeCfg,
  writeNetRules,
  usbPairAction,
  rulesPresent: {
    POWER_TRUNK_30MIL: readCfg?.config?.Physics?.Track?.POWER_TRUNK_30MIL?.form?.data?.['1'] || null,
    POWER_SW_20MIL: readCfg?.config?.Physics?.Track?.POWER_SW_20MIL?.form?.data?.['1'] || null,
    RF_50R_14MIL: readCfg?.config?.Physics?.Track?.RF_50R_14MIL?.form?.data?.['1'] || null,
  },
  netReadback,
  differentialPairs: readPairs,
  autorouterRules: {
    POWER_TRUNK_30MIL: obj.rules?.trackWidths?.POWER_TRUNK_30MIL || null,
    POWER_SW_20MIL: obj.rules?.trackWidths?.POWER_SW_20MIL || null,
    RF_50R_14MIL: obj.rules?.trackWidths?.RF_50R_14MIL || null,
  },
  autoNets,
  autoDiffClasses: obj.classes?.differentialPairClasses || null,
};
