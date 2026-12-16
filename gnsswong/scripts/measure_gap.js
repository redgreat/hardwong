const tab = await eda.dmt_EditorControl.openDocument('77cc17c5bb230893').catch(() => null);
if (tab) await eda.dmt_EditorControl.waitForDocumentReady(tab);
const lines = (await eda.pcb_PrimitiveLine.getAll()) || [];
const out = {};
const vsysV = lines.find(l => l.primitiveId.startsWith('8e4924f5'));
const pmidD = lines.find(l => l.primitiveId.startsWith('633c4ef3'));
out.vsysW = vsysV ? vsysV.width : null;
out.pmidW = pmidD ? pmidD.width : null;
if (vsysV && pmidD) {
  const gap = Math.abs(vsysV.startX - pmidD.startX) - vsysV.width / 2 - pmidD.width / 2;
  out.edgeGap = +gap.toFixed(2);
}
// also GND via (2380,1155) vs VSYS diagonal clearance
out.vsysDiag = lines.filter(l => l.net === 'VSYS' && l.layer === 2 && l.startY >= 1100 && l.startY < 1250).map(l => ({ x1: +l.startX.toFixed(1), y1: +l.startY.toFixed(1), x2: +l.endX.toFixed(1), y2: +l.endY.toFixed(1), w: l.width }));
return out;
