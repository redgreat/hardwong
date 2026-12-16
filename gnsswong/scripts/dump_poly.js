const tab = await eda.dmt_EditorControl.openDocument('77cc17c5bb230893').catch(() => null);
if (tab) await eda.dmt_EditorControl.waitForDocumentReady(tab);
const polys = (await eda.pcb_PrimitivePolyline.getAll()) || [];
const pmid = polys.filter(l => l.net === 'PMID');
return pmid.map(l => ({ id: l.primitiveId, L: l.layer, w: l.lineWidth, geo: l.complexPolygon || l.polygon || JSON.stringify(l).slice(0, 300) }));
