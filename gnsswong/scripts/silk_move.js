const tab = await eda.dmt_EditorControl.openDocument('77cc17c5bb230893').catch(() => null);
if (tab) await eda.dmt_EditorControl.waitForDocumentReady(tab);
const strs = await eda.pcb_PrimitiveString.getAll();
const plan = { 'wangcw': [700, 1150], '20261206': [700, 1240], 'ver 1.1': [700, 1330] };
const done = [];
for (const s of strs || []) {
  const t = await s.getState_Text();
  const p = plan[t];
  if (p) { await s.setState_X(p[0]); await s.setState_Y(p[1]); await s.toSync(); done.push(t + '->' + p); }
}
await eda.pcb_Document.save();
return done;
