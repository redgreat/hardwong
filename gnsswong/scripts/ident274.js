const tab = await eda.dmt_EditorControl.openDocument('77cc17c5bb230893').catch(() => null);
if (tab) await eda.dmt_EditorControl.waitForDocumentReady(tab);
const lines = (await eda.pcb_PrimitiveLine.getAll()) || [];
const hit = lines.find(l => l.primitiveId.startsWith('274e42af'));
if (!hit) return { none: true };
return { net: hit.net, L: hit.layer, x1: hit.startX, y1: hit.startY, x2: hit.endX, y2: hit.endY, w: hit.lineWidth, id: hit.primitiveId };
