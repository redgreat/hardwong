const tab = await eda.dmt_EditorControl.openDocument('77cc17c5bb230893').catch(() => null);
if (tab) await eda.dmt_EditorControl.waitForDocumentReady(tab);
const lines = (await eda.pcb_PrimitiveLine.getAll()) || [];
const v = lines.find(l => l.net === 'VSYS' && l.layer === 2 && Math.abs(l.startX - 2351) < 0.5 && Math.abs(l.startY - 1141.4) < 1);
const p = lines.find(l => l.net === 'PMID' && l.layer === 2 && Math.abs(l.startX - 2335) < 0.5 && Math.abs(l.startY - 1065) < 1);
const out = {};
if (v) { out.vsysKeys = Object.keys(v).filter(k => typeof v[k] !== 'object').slice(0, 25); out.vsysW = v.width ?? v.lineWidth ?? v.getState_LineWidth?.(); }
if (p) { out.pmidW = p.width ?? p.lineWidth ?? p.getState_LineWidth?.(); }
return out;
