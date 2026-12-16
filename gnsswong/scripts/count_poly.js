const tab = await eda.dmt_EditorControl.openDocument('77cc17c5bb230893').catch(() => null);
if (tab) await eda.dmt_EditorControl.waitForDocumentReady(tab);
const polys = (await eda.pcb_PrimitivePolyline.getAll().catch(e => null)) || [];
const pmid = polys.filter(l => l.net === 'PMID' || (l.getState_NetName && l.getState_NetName() === 'PMID'));
const sample = polys[0] ? Object.keys(polys[0]).filter(k => typeof polys[0][k] !== 'function').slice(0, 30) : [];
return { total: polys.length, pmidCount: pmid.length, sampleKeys: sample,
  pmid: pmid.map(l => { const o = {}; for (const k of Object.keys(l)) if (typeof l[k] !== 'function' && typeof l[k] !== 'object') o[k] = l[k]; return o; }).slice(0, 10) };
