async function toB64(f) {
  const buf = await f.arrayBuffer();
  const u8 = new Uint8Array(buf);
  let bin = '';
  for (let i = 0; i < u8.length; i += 8192) bin += String.fromCharCode.apply(null, u8.subarray(i, i + 8192));
  return { b64: btoa(bin), name: f.name, size: u8.length };
}
const out = {};
try { out.pnp = await toB64(await eda.pcb_ManufactureData.getPickAndPlaceFile()); } catch(e) { out.pnp = { err: String(e).slice(0,200) }; }
try { out.bom = await toB64(await eda.pcb_ManufactureData.getBomFile()); } catch(e) { out.bom = { err: String(e).slice(0,200) }; }
return out;
