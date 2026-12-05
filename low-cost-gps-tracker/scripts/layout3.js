// Compact third-pass layout: 66 x 48 mm board. Greedy packing by footprint area, with keep-out zones for the two built-in antennas.
// Units are mil, origin top-left.
const W = 2700, H = 1950, GAP = 40;
let tab = null;
for (let i = 0; i < 10 && !tab; i++) { tab = await eda.dmt_EditorControl.openDocument('77cc17c5bb230893').catch(() => null); if (!tab) await new Promise(r => setTimeout(r, 2000)); }
if (!tab) return { err: 'PCB tab not opened' };
await eda.dmt_EditorControl.waitForDocumentReady(tab);

const cleared = await eda.pcb_Document.clearRouting().catch(e => 'ERR ' + e.message);

const polys = await eda.pcb_PrimitivePolyline.getAll();
const oldIds = (polys || []).filter(p => p.getState_Layer() === 11).map(p => p.getState_PrimitiveId());
if (oldIds.length) await eda.pcb_PrimitivePolyline.delete(oldIds);
await eda.pcb_PrimitivePolyline.create('', 11, eda.pcb_MathPolygon.createPolygon([0, 0, 'L', W, 0, W, H, 0, H, 0, 0]), 10, false);

// Keep-out zones (no components): 4G antenna strip on top, GNSS ceramic antenna on the right edge.
const placed = [
  [0, 0, W, 400],          // ADCP001 4G antenna strip (49.6 x 8 mm)
  [2280, 760, W, 1160],    // W3011 GNSS ceramic antenna + clearance
];
// Footprint boxes (width, height) including clearance, mil.
const size = {
  U2: [720, 660], U1: [720, 620], U3: [460, 460], U7: [280, 280], L1: [240, 240], L2: [240, 240],
  U8: [200, 160], U10: [180, 150], U11: [180, 150], U4: [170, 170], U5: [170, 170], U6: [300, 260],
  U12: [360, 320], J1: [380, 300], BT1: [320, 200], SW1: [180, 180], SW2: [180, 180], SW3: [260, 220],
  ANT1: [200, 200], ANT2: [2000, 360], BT2: [220, 220], BT1: [420, 260],
};
for (const d of ['R1','R2','R3','R4','R5','R6','R7','R8','R9','R10','R11','R12','R13','R14','D1','D2','D3','D4']) size[d] = [110, 80];
for (let i = 1; i <= 20; i++) size['C' + i] = [110, 80];
const fixed = { ANT2: [1300, 200], ANT1: [2480, 960] };

const overlap = (a, b) => a[0] < b[2] && b[0] < a[2] && a[1] < b[3] && b[1] < a[3];
const pos = {};
for (const [d, p] of Object.entries(fixed)) {
  const [w, h] = size[d];
  const box = [p[0] - w / 2, p[1] - h / 2, p[0] + w / 2, p[1] + h / 2];
  pos[d] = p; placed.push(box);
}
const order = Object.keys(size).filter(d => !fixed[d]).sort((a, b) => size[b][0] * size[b][1] - size[a][0] * size[a][1]);
const failed = [];
for (const d of order) {
  const [w, h] = size[d];
  let found = null;
  for (let y = 400 + GAP + h / 2; y <= H - GAP - h / 2 && !found; y += 20) {
    for (let x = GAP + w / 2; x <= W - GAP - w / 2 && !found; x += 20) {
      const box = [x - w / 2 - GAP / 2, y - h / 2 - GAP / 2, x + w / 2 + GAP / 2, y + h / 2 + GAP / 2];
      if (box[0] < 0 || box[1] < 0 || box[2] > W || box[3] > H) continue;
      if (placed.some(p => overlap(box, p))) continue;
      found = [x, y];
      placed.push(box);
    }
  }
  if (found) pos[d] = found; else failed.push(d);
}

const comps = await eda.pcb_PrimitiveComponent.getAll();
let moved = 0;
for (const c of comps || []) {
  const d = c.getState_Designator();
  const p = pos[d];
  if (!p) continue;
  await eda.pcb_PrimitiveComponent.modify(c.getState_PrimitiveId(), { x: Math.round(p[0]), y: Math.round(p[1]), rotation: 0 });
  moved++;
}
const used = placed.reduce((s, b) => s + (b[2] - b[0]) * (b[3] - b[1]), 0);
return { cleared, board: [W, H], moved, failed, fillPct: Math.round(100 * used / (W * H)) };
