const f = await eda.pcb_ManufactureData.getGerberFile('gnsswong-v1.1', false, 'mm');
const buf = await f.arrayBuffer();
const u8 = new Uint8Array(buf);
let bin = '';
const CH = 8192;
for (let i = 0; i < u8.length; i += CH) bin += String.fromCharCode.apply(null, u8.subarray(i, i + CH));
return { b64: btoa(bin), size: u8.length, name: f.name, magic: [u8[0], u8[1]] };
