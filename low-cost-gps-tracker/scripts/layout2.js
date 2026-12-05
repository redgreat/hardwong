// Second-pass placement: bigger board, ICs spaced by function, each passive placed next to its main IC
// with a greedy collision check. Units are mil, origin top-left.
const W = 4000, H = 3400;
let tab = null;
for (let i = 0; i < 10 && !tab; i++) {
  tab = await eda.dmt_EditorControl.openDocument('77cc17c5bb230893').catch(() => null);
  if (!tab) await new Promise(r => setTimeout(r, 2000));
}
if (!tab) return { err: 'PCB tab not opened' };
await eda.dmt_EditorControl.waitForDocumentReady(tab);

// Replace the old outline (layer 11) with the new one.
const polys = await eda.pcb_PrimitivePolyline.getAll();
const oldIds = (polys || []).filter(p => p.getState_Layer() === 11).map(p => p.getState_PrimitiveId());
if (oldIds.length) await eda.pcb_PrimitivePolyline.delete(oldIds);
const poly = eda.pcb_MathPolygon.createPolygon([0, 0, 'L', W, 0, W, H, 0, H, 0, 0]);
await eda.pcb_PrimitivePolyline.create('', 11, poly, 10, false);

// IC centres and approximate half sizes (mil).
const ic = {
  J2: [500, 220, 170, 130], J3: [900, 220, 90, 90], J4: [3500, 220, 170, 130], J5: [3100, 220, 90, 90],
  U3: [1000, 750, 220, 220], U1: [800, 1700, 350, 300], U2: [2300, 1100, 390, 340], U12: [3500, 1100, 170, 150],
  U4: [1500, 1800, 110, 90], U5: [1800, 1800, 80, 80], U6: [2100, 1800, 130, 160],
  U7: [1200, 2550, 150, 150], L1: [1600, 2550, 110, 110], U8: [1900, 2550, 90, 70], L2: [2200, 2550, 110, 110],
  U10: [2500, 2550, 80, 70], U11: [2800, 2550, 80, 70], BT1: [500, 2900, 140, 80], J1: [1800, 3150, 200, 130],
  SW1: [3000, 2950, 80, 80], SW2: [3300, 2950, 80, 80], SW3: [3600, 2950, 80, 80],
};
// Main IC each passive belongs to (by its net).
const anchor = {
  R1: 'U1', R2: 'U1', R3: 'U3', R4: 'U3', R5: 'U7', R6: 'U8', R7: 'U8', R8: 'J1', R9: 'J1', R10: 'U2', R11: 'U1',
  D1: 'U2', D2: 'U1', C1: 'U1', C2: 'U7', C3: 'U7', C4: 'U7', C5: 'U7', C6: 'U7', C7: 'U7', C8: 'U7', C9: 'U2', C10: 'U2',
  C11: 'U10', C12: 'U10', C13: 'U11', C14: 'U1', C15: 'U5', C16: 'U4', C17: 'U6', C18: 'U3', C19: 'U3', C20: 'U2',
};
const placed = [];
const overlap = (a, b, pad) => Math.abs(a[0] - b[0]) < a[2] + b[2] + pad && Math.abs(a[1] - b[1]) < a[3] + b[3] + pad;
for (const [k, v] of Object.entries(ic)) placed.push([v[0], v[1], v[2], v[3]]);
const pos = {};
const passives = Object.keys(anchor);
for (const d of passives) {
  const [ax, ay, hw, hh] = ic[anchor[d]];
  let done = false;
  for (let r = 0; r < 2000 && !done; r += 50) {
    for (let a = 0; a < 16 && !done; a++) {
      const th = (a / 16) * Math.PI * 2;
      const x = Math.round(ax + Math.cos(th) * (hw + 120 + r)), y = Math.round(ay + Math.sin(th) * (hh + 120 + r));
      if (x < 80 || y < 80 || x > W - 80 || y > H - 80) continue;
      const box = [x, y, 70, 45];
      if (placed.some(p => overlap(box, p, 40))) continue;
      placed.push(box); pos[d] = [x, y]; done = true;
    }
  }
  if (!done) pos[d] = [ax, ay];
}
const allPos = { ...Object.fromEntries(Object.entries(ic).map(([k, v]) => [k, [v[0], v[1]]])), ...pos };

const comps = await eda.pcb_PrimitiveComponent.getAll();
const res = [];
for (const c of comps || []) {
  const d = c.getState_Designator();
  const p = allPos[d];
  if (!p) { res.push(d + ':nopos'); continue; }
  await eda.pcb_PrimitiveComponent.modify(c.getState_PrimitiveId(), { x: p[0], y: p[1], rotation: 0 });
}
return { board: [W, H], outlineReplaced: oldIds.length, moved: (comps || []).length, missing: res };
