const tab = await eda.dmt_EditorControl.openDocument('77cc17c5bb230893').catch(() => null);
if (tab) await eda.dmt_EditorControl.waitForDocumentReady(tab);
const spots = [
  [1300, 380],   // ANT2 (4G antenna) GND, top strip keep-out
  [2480, 1120],  // ANT1 (GNSS antenna) GND, right keep-out edge
  [2000, 1292],  // USB-C shield ground
];
const out = [];
for (const [x, y] of spots) {
  try { const v = await eda.pcb_PrimitiveVia.create('GND', x, y, 12, 24); out.push(v ? 'ok' : 'null'); }
  catch (e) { out.push('ERR ' + e.message); }
}
try { await eda.pcb_PrimitivePour.rebuildAllCopperRegions(); } catch (e) {}
await eda.pcb_Document.save();
return { vias: out };
