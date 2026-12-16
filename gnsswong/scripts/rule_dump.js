const tab = await eda.dmt_EditorControl.openDocument('77cc17c5bb230893').catch(() => null);
if (tab) await eda.dmt_EditorControl.waitForDocumentReady(tab);
const out = {};
// try various rule APIs
for (const ns of ['pcb_DesignRule', 'pcb_Rule', 'pcb_Drc']) {
  if (eda[ns]) out[ns] = Object.getOwnPropertyNames(eda[ns]).filter(k => typeof eda[ns][k] === 'function').slice(0, 20);
}
try {
  const r = await eda.pcb_Drc.getDesignRules?.();
  out.rules = r ? JSON.stringify(r).slice(0, 1500) : 'null';
} catch (e) { out.ruleErr = e.message.slice(0, 80); }
return out;
