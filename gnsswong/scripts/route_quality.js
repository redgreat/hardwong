const tab = await eda.dmt_EditorControl.openDocument('77cc17c5bb230893').catch(() => null);
if (tab) await eda.dmt_EditorControl.waitForDocumentReady(tab);

const lines = (await eda.pcb_PrimitiveLine.getAll()) || [];
const vias = (await eda.pcb_PrimitiveVia.getAll()) || [];

function round(n, digits = 1) {
  const scale = 10 ** digits;
  return Math.round((n || 0) * scale) / scale;
}
function len(l) {
  return Math.hypot((l.endX || 0) - (l.startX || 0), (l.endY || 0) - (l.startY || 0));
}
function addLen(obj, key, value) {
  const k = String(round(Number(key), 2));
  obj[k] = round((obj[k] || 0) + value, 1);
}
function summarizeNet(net) {
  const nl = lines.filter(l => l.net === net);
  const nv = vias.filter(v => v.net === net);
  const widthLen = {};
  const layerLen = {};
  const segments = [];
  let total = 0;
  let zeroLen = 0;
  for (const l of nl) {
    const d = len(l);
    total += d;
    if (d < 0.5) zeroLen++;
    addLen(widthLen, l.lineWidth || 0, d);
    addLen(layerLen, l.layer, d);
    segments.push({
      layer: l.layer,
      width: round(l.lineWidth, 2),
      len: round(d),
      x1: round(l.startX), y1: round(l.startY),
      x2: round(l.endX), y2: round(l.endY),
    });
  }
  return {
    lines: nl.length,
    vias: nv.length,
    zeroLen,
    lengthMil: round(total),
    widthLenMil: widthLen,
    layerLenMil: layerLen,
    segments: segments.sort((a, b) => b.len - a.len),
  };
}

const targetNets = [
  'VBUS', 'VBAT', 'VSYS', 'V4G',
  'SW', 'PMID', 'REGN', 'L_BB1', 'L_BB2', '+3V3', '+3V3_GNSS',
  'GNSS_RF', 'ANT4G', 'USB_DP', 'USB_DM', 'GND', 'BTST',
];
const nets = {};
for (const n of targetNets) nets[n] = summarizeNet(n);

function narrowSegments(net, minLen, maxWidth) {
  return (nets[net]?.segments || []).filter(s => s.len >= minLen && s.width < maxWidth)
    .slice(0, 20);
}
const narrow = {};
for (const n of ['VBUS', 'VBAT', 'VSYS', 'V4G']) narrow[n] = narrowSegments(n, 80, 15);
for (const n of ['SW', 'PMID', 'REGN', 'L_BB1', 'L_BB2', '+3V3', '+3V3_GNSS']) narrow[n] = narrowSegments(n, 50, 12);

const layer15 = lines.filter(l => l.layer === 15);
const layer15Len = layer15.reduce((s, l) => s + len(l), 0);
const layer15Nets = {};
for (const l of layer15) layer15Nets[l.net] = round((layer15Nets[l.net] || 0) + len(l), 1);

const viaSize = {};
for (const v of vias) {
  const key = `${round(v.diameter, 1)}/${round(v.holeDiameter, 1)}`;
  viaSize[key] = (viaSize[key] || 0) + 1;
}
const viaNets = {};
for (const v of vias) viaNets[v.net] = (viaNets[v.net] || 0) + 1;

function rfAssessment(net) {
  const s = nets[net];
  if (!s) return null;
  const badWidth = s.segments.filter(x => x.width < 12 || x.width > 16).length;
  const innerLen = Object.entries(s.layerLenMil)
    .filter(([layer]) => !['1', '2'].includes(layer))
    .reduce((sum, [, v]) => sum + v, 0);
  return {
    lengthMil: s.lengthMil,
    vias: s.vias,
    badWidthSegments: badWidth,
    innerLayerLenMil: round(innerLen),
    layerLenMil: s.layerLenMil,
    longestSegments: s.segments.slice(0, 8),
  };
}

const usb = {
  dm: nets.USB_DM,
  dp: nets.USB_DP,
  totalLengthMismatchMil: round(Math.abs((nets.USB_DM?.lengthMil || 0) - (nets.USB_DP?.lengthMil || 0))),
};

return {
  generatedAt: new Date().toISOString(),
  counts: {
    lines: lines.length,
    vias: vias.length,
  },
  layer15: {
    segments: layer15.length,
    lengthMil: round(layer15Len),
    nets: layer15Nets,
  },
  viaSize,
  highViaNets: Object.fromEntries(Object.entries(viaNets).filter(([, n]) => n >= 8).sort((a, b) => b[1] - a[1]).slice(0, 20)),
  powerAndCriticalNets: nets,
  narrowBottlenecks: narrow,
  rf: {
    GNSS_RF: rfAssessment('GNSS_RF'),
    ANT4G: rfAssessment('ANT4G'),
  },
  usb,
};
