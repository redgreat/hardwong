const tab = await eda.dmt_EditorControl.openDocument('77cc17c5bb230893').catch(() => null);
if (tab) await eda.dmt_EditorControl.waitForDocumentReady(tab);
// slots live in pads/holes of connector or as board cutouts - search holes near (451,525) and (367,496)
const holes = await eda.pcb_PrimitiveHole?.getAll?.().catch(() => null);
const out = { hasHoleApi: !!holes };
if (holes) out.near = holes.filter(h => Math.abs(h.x - 400) < 120 && Math.abs(h.y - 500) < 80).map(h => ({ x: h.x, y: h.y, d: h.diameter }));
// check slot region primitive
for (const k of Object.keys(eda)) if (/slot|hole|region/i.test(k)) out['api_' + k] = 1;
return out;
