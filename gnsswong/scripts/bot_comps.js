const tab = await eda.dmt_EditorControl.openDocument('77cc17c5bb230893').catch(() => null);
if (tab) await eda.dmt_EditorControl.waitForDocumentReady(tab);
const comps = await eda.pcb_PrimitiveComponent.getAll();
const bot = (comps||[]).filter(c => c.layer === 2)
  .map(c => ({ des: c.designator, x: Math.round(c.x), y: Math.round(c.y), rot: c.rotation||0 }))
  .sort((a,b)=>a.y-b.y || a.x-b.x);
const top = (comps||[]).filter(c => c.layer === 1).length;
return { bottomCount: bot.length, topCount: top, bot };
