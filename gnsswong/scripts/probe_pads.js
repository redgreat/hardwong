const tab = await eda.dmt_EditorControl.openDocument('77cc17c5bb230893').catch(() => null);
if (tab) await eda.dmt_EditorControl.waitForDocumentReady(tab);
const A = __CLI__.args || {};
const pads = (await eda.pcb_PrimitivePad.getAll()) || [];
const out = [];
for (const p of pads) {
  if (p.x>=A.x1&&p.x<=A.x2&&p.y>=A.y1&&p.y<=A.y2) {
    const spec = Array.isArray(p.pad) ? p.pad : null;
    let w=20,h=20;
    if (spec && spec[0]==='RECT'){w=spec[1];h=spec[2];}
    const rot=p.rotation||0;
    if (Math.abs(Math.abs(rot)-90)<1||Math.abs(Math.abs(rot)-270)<1) [w,h]=[h,w];
    out.push({ net: p.net, num: p.padNumber, x:+p.x.toFixed(1), y:+p.y.toFixed(1), L:p.layer, w:+w.toFixed(1), h:+h.toFixed(1),
      span:`x${(p.x-w/2).toFixed(0)}-${(p.x+w/2).toFixed(0)} y${(p.y-h/2).toFixed(0)}-${(p.y+h/2).toFixed(0)}` });
  }
}
return out;
