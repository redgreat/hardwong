const tab = await eda.dmt_EditorControl.openDocument('77cc17c5bb230893').catch(() => null);
if (tab) await eda.dmt_EditorControl.waitForDocumentReady(tab);
const out = {};
const lines = await eda.pcb_PrimitiveLine.getAll();
const vias = await eda.pcb_PrimitiveVia.getAll();
out.counts = { lines: (lines || []).length, vias: (vias || []).length };
const v0 = (vias || [])[0];
out.viaKeys = v0 ? Object.keys(v0).slice(0, 30) : null;
// delete my PMID additions
const myLines = (lines || []).filter(l => l.net === 'PMID').map(l => l.primitiveId);
try { if (myLines.length) await eda.pcb_PrimitiveLine.delete(myLines); out.myLines = myLines.length; } catch (e) { out.myLines = 'ERR ' + e.message; }
const viaPt = (v) => [v.getState_X ? v.getState_X() : v.x, v.getState_Y ? v.getState_Y() : v.y];
const myVias = (vias || []).filter(v => { const [x, y] = viaPt(v); return (Math.abs(x - 2189) < 6 && Math.abs(y - 1447) < 6) || (Math.abs(x - 2538) < 6 && Math.abs(y - 1447) < 6) || (Math.abs(x - 1232) < 6 && Math.abs(y - 465) < 6); }).map(v => v.getState_PrimitiveId ? v.getState_PrimitiveId() : v.primitiveId);
try { if (myVias.length) await eda.pcb_PrimitiveVia.delete(myVias); out.myVias = myVias.length; } catch (e) { out.myVias = 'ERR ' + e.message; }
return out;
