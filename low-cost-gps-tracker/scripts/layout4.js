// Fourth-pass layout using real pad extents (no overlap). Tries increasing board sizes until every part fits,
// then rebuilds outline, GND pours (bottom + inner1, antenna keep-outs cut out) and the board marking on bottom silk.
const tab = await eda.dmt_EditorControl.openDocument('77cc17c5bb230893').catch(() => null);
if (tab) await eda.dmt_EditorControl.waitForDocumentReady(tab);
const MARGIN = 30;
await eda.pcb_Document.clearRouting();

const comps = await eda.pcb_PrimitiveComponent.getAll();
const info = {};
for (const c of comps || []) {
  const d = c.getState_Designator();
  const pins = await eda.pcb_PrimitiveComponent.getAllPinsByPrimitiveId(c.getState_PrimitiveId());
  let x0 = Infinity, y0 = Infinity, x1 = -Infinity, y1 = -Infinity;
  for (const p of pins || []) {
    const sh = p.getState_Pad ? p.getState_Pad() : p.pad;
    const w = Number.isFinite(sh?.[1]) ? sh[1] : 40, h = Number.isFinite(sh?.[2]) ? sh[2] : 40;
    const px = p.getState_X ? p.getState_X() : p.x, py = p.getState_Y ? p.getState_Y() : p.y;
    x0 = Math.min(x0, px - w / 2); x1 = Math.max(x1, px + w / 2); y0 = Math.min(y0, py - h / 2); y1 = Math.max(y1, py + h / 2);
  }
  const cx = c.getState_X(), cy = c.getState_Y();
  const body = { U1: [654, 520], U2: [697, 622], U12: [484, 396], ANT2: [1953, 315], BT2: [189, 189], L1: [157, 157], L2: [157, 157], J1: [352, 287], BT1: [300, 240] };
  const bw = Math.max(x1 - x0, body[d] ? body[d][0] : 0), bh = Math.max(y1 - y0, body[d] ? body[d][1] : 0);
  info[d] = { c, w: bw + 2 * MARGIN, h: bh + 2 * MARGIN, ox: (x0 + x1) / 2 - cx, oy: (y0 + y1) / 2 - cy };
}

const overlap = (a, b) => a[0] < b[2] && b[0] < a[2] && a[1] < b[3] && b[1] < a[3];
function pack(W, H) {
  const placed = [];
  const at = {};
  const put = (d, x, y) => { const i = info[d]; const box = [x - i.w / 2, y - i.h / 2, x + i.w / 2, y + i.h / 2]; placed.push(box); at[d] = [x, y]; };
  // Fixed: 4G antenna centred on the top edge, GNSS ceramic antenna on the right edge.
  put('ANT2', W / 2, info.ANT2.h / 2 + 20);
  put('ANT1', W - info.ANT1.w / 2 - 20, 960);
  placed.push([0, 0, W, Math.max(420, info.ANT2.h + 60)]);
  placed.push([W - 420, 700, W, 1220]);
  const order = Object.keys(info).filter(d => !at[d]).sort((a, b) => info[b].w * info[b].h - info[a].w * info[a].h);
  for (const d of order) {
    const { w, h } = info[d];
    let ok = false;
    for (let y = h / 2 + 20; y <= H - h / 2 - 20 && !ok; y += 10)
      for (let x = w / 2 + 20; x <= W - w / 2 - 20 && !ok; x += 10) {
        const box = [x - w / 2, y - h / 2, x + w / 2, y + h / 2];
        if (placed.some(p => overlap(box, p))) continue;
        placed.push(box); at[d] = [x, y]; ok = true;
      }
    if (!ok) return null;
  }
  return at;
}
let W = 0, H = 0, at = null;
for (const [w, h] of [[2700, 1950], [2800, 2000], [2900, 2100], [3000, 2200], [3100, 2300], [3200, 2400]]) {
  at = pack(w, h);
  if (at) { W = w; H = h; break; }
}
if (!at) return { err: 'does not fit up to 3200x2400' };

for (const [d, p] of Object.entries(at)) {
  const i = info[d];
  await eda.pcb_PrimitiveComponent.modify(i.c.getState_PrimitiveId(), { x: Math.round(p[0] - i.ox), y: Math.round(p[1] - i.oy), rotation: 0 });
}

// Outline
const polys = await eda.pcb_PrimitivePolyline.getAll();
const outl = (polys || []).filter(p => p.getState_Layer() === 11).map(p => p.getState_PrimitiveId());
if (outl.length) await eda.pcb_PrimitivePolyline.delete(outl);
await eda.pcb_PrimitivePolyline.create('', 11, eda.pcb_MathPolygon.createPolygon([0, 0, 'L', W, 0, W, H, 0, H, 0, 0]), 10, false);

// GND pours with antenna keep-outs
const pours = await eda.pcb_PrimitivePour.getAll();
const pIds = (pours || []).map(p => p.getState_PrimitiveId());
if (pIds.length) await eda.pcb_PrimitivePour.delete(pIds);
const top = Math.max(420, info.ANT2.h + 60);
for (const layer of [2, 15]) {
  const poly = eda.pcb_MathPolygon.createPolygon([0, top, 'L', W - 420, top, W - 420, 1220, W, 1220, W, H, 0, H, 0, top]);
  await eda.pcb_PrimitivePour.create('GND', layer, poly, undefined, 'GND', 0, undefined, false);
}

// Board marking: move to bottom silkscreen (layer 4, mirrored), no parts on the bottom side.
const strs = await eda.pcb_PrimitiveString.getAll();
const sIds = (strs || []).filter(s => /GPS TRACKER|HW V1|DESIGN:|github\.com/.test(s.getState_Text())).map(s => s.getState_PrimitiveId());
if (sIds.length) await eda.pcb_PrimitiveString.delete(sIds);
const mark = [['LOW-COST GPS TRACKER', 60], ['HW V1.0   2026-12-05', 46], ['DESIGN: wangcw', 36], ['ESP32-C3 / MAX-M10S / ML307R', 32], ['github.com/hardwong/low-cost-gps-tracker', 30]];
let y = H - 700;
for (const [t, s] of mark) { await eda.pcb_PrimitiveString.create(4, W - 150, y, t, 'Arial', s, 6, 7, 0, false, 0, true, false); y += s + 40; }

await eda.pcb_Document.save();
return { board: [W, H], mm: [Math.round(W * 0.0254), Math.round(H * 0.0254)], placed: Object.keys(at).length, U12: [Math.round(info.U12.w), Math.round(info.U12.h)], U2: [Math.round(info.U2.w), Math.round(info.U2.h)] };
