const tab = await eda.dmt_EditorControl.openDocument('77cc17c5bb230893').catch(() => null);
if (tab) await eda.dmt_EditorControl.waitForDocumentReady(tab);
const out = {};
const vias = (await eda.pcb_PrimitiveVia.getAll()) || [];
const dup = vias.find(v => v.net === 'GND' && Math.abs(v.x - 366) < 1.5 && Math.abs(v.y - 490) < 1.5);
if (dup) { await eda.pcb_PrimitiveVia.delete([dup.primitiveId]); out.dupDel = true; }
// slot geometry: what is at (451,525)? probe region primitives
try {
  const regions = (await eda.pcb_PrimitiveRegion.getAll?.().catch(() => null)) || [];
  out.regionCount = regions.length;
  out.nearSlot = regions.filter(r => JSON.stringify(r).includes('45')).slice(0, 3).map(r => JSON.stringify(r).slice(0, 200));
} catch (e) { out.regionErr = e.message.slice(0, 60); }
try { await eda.pcb_PrimitivePour.rebuildAllCopperRegions(); } catch (e) {}
const r = await eda.pcb_Drc.checkDetailed({ includeGroups: false }).catch(e => ({ err: e.message }));
out.total = r.totalCount;
out.spacing = (r.violations || []).filter(v => /Spacing/i.test(v.errorType || '')).map(v => `@${Math.round(v.position.x)},${Math.round(v.position.y)}`);
return out;
