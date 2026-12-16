const tab = await eda.dmt_EditorControl.openDocument('77cc17c5bb230893').catch(() => null);
if (tab) await eda.dmt_EditorControl.waitForDocumentReady(tab);
const strs = await eda.pcb_PrimitiveString.getAll();
const comps = await eda.pcb_PrimitiveComponent.getAll();
// bottom-layer components near the text area
const near = (comps||[]).filter(c => c.layer === 2 && c.x > 600 && c.x < 1300 && c.y > 900 && c.y < 1400)
  .map(c => ({ des: c.designator, x: Math.round(c.x), y: Math.round(c.y) }));
return {
  strings: (strs||[]).map(s => { const o = {}; for (const k of Object.keys(s)) if (typeof s[k] !== 'function' && typeof s[k] !== 'object') o[k] = s[k]; return o; }),
  bottomCompsNear: near,
};
