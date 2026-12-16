const tab = await eda.dmt_EditorControl.openDocument('77cc17c5bb230893').catch(() => null);
if (tab) await eda.dmt_EditorControl.waitForDocumentReady(tab);
const lines = await eda.pcb_PrimitiveLine.getAll();
const l = (lines || [])[0];
const keys = l ? Object.keys(l).slice(0, 60) : null;
let geo = null;
for (const k of ['getState_Polyline', 'getState_Points', 'getState_Path', 'getState_Geometry', 'getState_Vertices']) { if (l && typeof l[k] === 'function') { try { geo = { k, v: JSON.stringify(l[k]()).slice(0, 200) }; } catch (e) { geo = { k, err: e.message }; } } }
return { n: (lines || []).length, keys, geo, sample: l ? JSON.stringify(l).slice(0, 400) : null };
