// Round 4: verified worker patching.
// Fixes vs round 3:
//  - self-restoring single-interception Worker wrapper (patch survives async Pk internals)
//  - engineConfig.layers in PHYSICAL order [1,15,16,2] so even unpatched logic picks bottom=2
//  - canary log line proves patch execution + region serialization
const tab = await eda.dmt_EditorControl.openDocument('77cc17c5bb230893').catch(() => null);
if (tab) await eda.dmt_EditorControl.waitForDocumentReady(tab);

async function withPatchedWorker(fn) {
  const workerPath = 'D:/wangcw/Documents/github/hardwong/low-cost-gps-tracker/backups/autoroute-worker-0.3.101.js';
  const f = await eda.sys_FileSystem.readFileFromFileSystem(workerPath);
  if (!f) throw new Error('cannot read local autoroute-worker copy');
  const origSrc = await f.text();

  const n1 = 'let Ao=st.layers[0].id,ws=st.layers[st.layers.length-1].id;';
  if (!origSrc.includes(n1)) throw new Error('patch point 1 not found');
  let patchedSrc = origSrc.replace(n1,
    'let Ao=(st.layers.find(t=>t.id===1)||st.layers[0]).id,ws=(st.layers.find(t=>t.id===2)||st.layers[st.layers.length-1]).id;');

  const n2 = 'function yn(t,n,e){let o=1/0';
  if (!patchedSrc.includes(n2)) throw new Error('patch point 2 not found');
  patchedSrc = patchedSrc.replace(n2,
    'function yn(t,n,e){if(t&&t.length&&typeof t[0]==="number"){let q=[],cx=null;for(let v of t){if(typeof v!=="number")continue;if(cx===null){cx=[v]}else{cx.push(v);q.push(cx);cx=null}}t=q}let o=1/0');

  const n3 = 'let s=JSON.stringify(o.prohibit||""),a=/TRACK|WIRE|ROUT|LINE/i.test(s),i=/VIA/i.test(s);if(!a&&!i)continue;';
  if (!patchedSrc.includes(n3)) throw new Error('patch point 3 not found');
  patchedSrc = patchedSrc.replace(n3, 'let a=true,i=true;if(!o.poly||!o.poly.length)continue;');

  // canary: prove patched execution + report serialization counts
  const n4 = 'xt("grid",z,"x",St,';
  if (!patchedSrc.includes(n4)) throw new Error('patch point 4 not found');
  patchedSrc = patchedSrc.replace(n4,
    'xt("PATCHED-WORKER regions",(st.regions||[]).length,"pads",(st.pads||[]).length,"layers",JSON.stringify(st.layers.map(t=>t.id))),xt("grid",z,"x",St,');

  const OriginalWorker = globalThis.Worker;
  const patchedUrl = globalThis.URL.createObjectURL(new globalThis.Blob([patchedSrc], { type: 'text/javascript' }));
  let intercepted = false;
  const WrappedWorker = function (url, options) {
    if (!intercepted) {
      intercepted = true;
      globalThis.Worker = OriginalWorker; // self-restore on first interception
      return new OriginalWorker(patchedUrl, options);
    }
    return new OriginalWorker(url, options);
  };
  WrappedWorker.prototype = OriginalWorker.prototype;
  globalThis.Worker = WrappedWorker;
  let res;
  try { res = await fn(); } finally {
    // restore no later than 90s even if the autorouter never spawns its worker
    setTimeout(() => { if (globalThis.Worker === WrappedWorker) globalThis.Worker = OriginalWorker; }, 90000);
  }
  return { res, intercepted: () => intercepted };
}

const before = {
  lines: ((await eda.pcb_PrimitiveLine.getAll()) || []).length,
  vias: ((await eda.pcb_PrimitiveVia.getAll()) || []).length,
  pads: ((await eda.pcb_PrimitivePad.getAll()) || []).length,
  pours: ((await eda.pcb_PrimitivePour.getAll()) || []).length,
  regions: ((await eda.pcb_PrimitiveRegion.getAll()) || []).length,
};

const engineConfig = {
  layers: [
    { id: 1, use: 'signal', dir: 'H', cost: 1.0 },
    { id: 15, use: 'plane', net: 'GND', nets: ['GND'] },
    { id: 16, use: 'signal', dir: 'H', cost: 2.4 },
    { id: 2, use: 'signal', dir: 'V', cost: 1.45 },
  ],
  pours: [
    { layer: 15, net: 'GND' },
  ],
  classes: [
    {
      name: 'PWR_TRUNK',
      nets: ['VBUS', 'VBAT', 'VSYS', 'V4G'],
      width: 30, neck: 12, priority: 95, viaCost: 1.1, layers: [1, 2, 16], neckCost: 3,
    },
    {
      name: 'PWR_SW',
      nets: ['SW', 'PMID', 'REGN', 'L_BB1', 'L_BB2', '+3V3', '+3V3_GNSS'],
      width: 20, neck: 8, priority: 85, viaCost: 1.1, layers: [1, 2, 16], neckCost: 3,
    },
    {
      name: 'GND_RET',
      nets: ['GND'],
      width: 10, neck: 8, priority: 10, viaCost: 0.6, layers: [1, 2, 16],
    },
  ],
  extraPairs: [
    { name: 'USB', p: 'USB_DP', n: 'USB_DM' },
  ],
  pairClasses: [
    { name: 'USB90', pairs: ['USB'], width: 9, gap: 6, tolerance: 40, layers: [1, 2], viaCost: 250 },
  ],
  skipNets: ['GND'],
};

const startedAt = new Date().toISOString();
const r = await withPatchedWorker(() => eda.pcb_Document.startAutoRouting({
  optimization: 2,
  existingPrimitiveMode: 'keep',
  engineConfig,
}));
// note: interception happens asynchronously inside Pk; report state a moment later
await new Promise(rr => setTimeout(rr, 3000));
return { startedAt, job: r?.res ?? r, before, interceptedAfter3s: r?.intercepted ? r.intercepted() : 'n/a' };
