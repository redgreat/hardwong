const tab = await eda.dmt_EditorControl.openDocument('77cc17c5bb230893').catch(() => null);
if (tab) await eda.dmt_EditorControl.waitForDocumentReady(tab);
const out = {};
const vias = (await eda.pcb_PrimitiveVia.getAll()) || [];
const v3 = vias.find(v => v.net === '+3V3' && Math.abs(v.x - 2313.4) < 2 && Math.abs(v.y - 1137.5) < 2);
if (v3) {
  await eda.pcb_PrimitiveVia.modify(v3.primitiveId, { diameter: 16, holeDiameter: 8 });
  out.shrunk = true;
}
const lines = (await eda.pcb_PrimitiveLine.getAll()) || [];
const d = lines.find(l => l.primitiveId.startsWith('01cb346e'));
if (d) { await eda.pcb_PrimitiveLine.modify(d.primitiveId, { lineWidth: 8 }); out.w8 = true; }
try { await eda.pcb_PrimitivePour.rebuildAllCopperRegions(); } catch (e) {}
await eda.pcb_Document.save();
const r = await eda.pcb_Drc.checkDetailed({ includeGroups: false }).catch(e => ({ err: e.message }));
out.total = r.totalCount;
out.viol = (r.violations || []).map(v => `${v.ruleName || ''}|${v.errorType}|@${Math.round(v.position.x)},${Math.round(v.position.y)}`);
return out;
