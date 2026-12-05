// PCB setup: 4 copper layers, 80 x 70 mm board outline, and a first-pass placement grouped by function.
// Units are mil. Origin top-left. RF connectors sit on the top edge, digital/MCU in the middle, power and passives at the bottom.
const W = 3200, H = 2800;
const tab = await eda.dmt_EditorControl.openDocument('77cc17c5bb230893');
await eda.dmt_EditorControl.waitForDocumentReady(tab);
const steps = {};
steps.layers = await eda.pcb_Layer.setTheNumberOfCopperLayers(4).catch(e => 'ERR ' + e.message);
try {
  const poly = eda.pcb_MathPolygon.createPolygon([0, 0, 'L', W, 0, W, H, 0, H, 0, 0]);
  const pl = await eda.pcb_PrimitivePolyline.create('', 11, poly, 10, false);
  steps.outline = pl ? 'ok' : 'null';
} catch (e) { steps.outline = 'ERR ' + e.message; }
const allLayers = await eda.pcb_Layer.getAllLayers();
steps.layerCount = (allLayers || []).filter(l => l.type === 'SIGNAL').length;

const pos = {
  J2: [400, 150], J3: [750, 150], J4: [2800, 150], J5: [2450, 150],
  U3: [1100, 500], U1: [600, 1100], U2: [1900, 1000], U12: [2800, 1000],
  U4: [1000, 1600], U5: [1250, 1600], U6: [1500, 1600],
  U7: [1000, 2000], L1: [1300, 2000], U8: [1600, 2000], L2: [1900, 2000],
  U10: [2200, 2000], U11: [2500, 2000],
  BT1: [300, 2300], J1: [1200, 2700], SW1: [600, 2550], SW2: [800, 2550], SW3: [700, 2350],
};
// Remaining small parts (resistors, LEDs, capacitors) go into a grid on the lower-right.
const rest = ['R1','R2','R3','R4','R5','R6','R7','R8','R9','R10','R11','D1','D2'];
for (let i = 1; i <= 20; i++) rest.push('C' + i);
rest.forEach((d, i) => { const col = i % 15, row = Math.floor(i / 15); pos[d] = [1500 + col * 110, 2250 + row * 150]; });

const comps = await eda.pcb_PrimitiveComponent.getAll();
const res = {};
for (const c of comps || []) {
  const d = c.getState_Designator();
  const p = pos[d];
  if (!p) { res[d] = 'no pos'; continue; }
  await eda.pcb_PrimitiveComponent.modify(c.getState_PrimitiveId(), { x: p[0], y: p[1], rotation: 0 });
  res[d] = p;
}
return { steps, board: [W, H], placed: Object.keys(res).length, missing: Object.entries(res).filter(([k, v]) => v === 'no pos').map(([k]) => k) };
