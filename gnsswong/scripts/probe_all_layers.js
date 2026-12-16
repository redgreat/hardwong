// all copper in box on every layer incl vias/pads, grouped by net
const tab = await eda.dmt_EditorControl.openDocument('77cc17c5bb230893').catch(() => null);
if (tab) await eda.dmt_EditorControl.waitForDocumentReady(tab);
const A = __CLI__.args || {};
const x1=A.x1,y1=A.y1,x2=A.x2,y2=A.y2;
const lines = (await eda.pcb_PrimitiveLine.getAll()) || [];
const vias = (await eda.pcb_PrimitiveVia.getAll()) || [];
const pads = (await eda.pcb_PrimitivePad.getAll()) || [];
const out = [];
for (const l of lines) {
  if (Math.min(l.startX,l.endX) <= x2 && Math.max(l.startX,l.endX) >= x1 && Math.min(l.startY,l.endY) <= y2 && Math.max(l.startY,l.endY) >= y1)
    out.push({ k: 'ln', net: l.net, L: l.layer, x1: Math.round(l.startX), y1: Math.round(l.startY), x2: Math.round(l.endX), y2: Math.round(l.endY), w: l.width });
}
for (const v of vias) if (v.x>=x1&&v.x<=x2&&v.y>=y1&&v.y<=y2) out.push({ k:'via', net: v.net, x: Math.round(v.x), y: Math.round(v.y), d: v.diameter||v.d });
for (const p of pads) if (p.x>=x1&&p.x<=x2&&p.y>=y1&&p.y<=y2) {
  const spec = Array.isArray(p.pad) ? p.pad : null;
  out.push({ k:'pad', net: p.net, num: p.padNumber, x: Math.round(p.x), y: Math.round(p.y), L: p.layer, shape: spec?spec[0]:'?', size: spec&&spec[0]!=='POLYGON'?spec.slice(1,3):'poly' });
}
return out;
