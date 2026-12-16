const tab = await eda.dmt_EditorControl.openDocument('77cc17c5bb230893').catch(() => null);
if (tab) await eda.dmt_EditorControl.waitForDocumentReady(tab);
const pours = (await eda.pcb_PrimitivePour.getAll().catch(() => [])) || [];
const p = pours.find(x => x.layer === 15) || pours[0];
return { layer: p.layer, poly: JSON.stringify(p.complexPolygon).slice(0, 800) };
