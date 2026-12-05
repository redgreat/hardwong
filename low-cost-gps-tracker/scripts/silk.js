// Board markings on the top silkscreen: project, hardware version, date, designer, repo.
// Placed in the bottom-left corner (mil). Layer 3 = top silkscreen.
const tab = await eda.dmt_EditorControl.openDocument('77cc17c5bb230893').catch(() => null);
if (tab) await eda.dmt_EditorControl.waitForDocumentReady(tab);
const lines = [
  ['LOW-COST GPS TRACKER', 60, 1790, 48],
  ['HW V1.0   2026-12-05', 60, 1720, 36],
  ['DESIGN: wangcw   MCU: ESP32-C3 GNSS: M10S 4G: ML307R', 60, 1660, 28],
  ['github.com/hardwong/low-cost-gps-tracker', 60, 1610, 28],
];
const out = [];
for (const [text, x, y, size] of lines) {
  try {
    const s = await eda.pcb_PrimitiveString.create(3, x, y, text, 'Arial', size, 6, 1, 0, false, 0, false, false);
    out.push(s ? 'ok' : 'null');
  } catch (e) { out.push('ERR ' + e.message); }
}
const saved = await eda.pcb_Document.save().catch(e => 'ERR ' + e.message);
return { out, saved: typeof saved === 'string' ? saved : (saved ?? null) };
