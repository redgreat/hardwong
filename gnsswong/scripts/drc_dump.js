// Run DRC and dump violations compactly.
const tab = await eda.dmt_EditorControl.openDocument('77cc17c5bb230893').catch(() => null);
if (tab) await eda.dmt_EditorControl.waitForDocumentReady(tab);
const r = await eda.pcb_Drc.checkDetailed({ includeGroups: false }).catch(e => ({ err: e.message }));
if (r.err) return { err: r.err };
const violations = r.violations || [];
const byRule = {};
for (const x of violations) {
  const k = (x.ruleName || '?') + '|' + (x.errorType || '?');
  byRule[k] = (byRule[k] || 0) + 1;
}
const rows = violations.map(x => ({
  rule: x.ruleName, etype: x.errorType,
  x: x.x ?? x.posX ?? null, y: x.y ?? x.posY ?? null,
  keys: Object.keys(x).filter(k => !/^(ruleName|errorType)$/.test(k)).slice(0, 12),
  sample: JSON.stringify(x).slice(0, 260),
}));
return { total: violations.length, byRule, first: rows.slice(0, 6) };
