const comps = await eda.pcb_PrimitiveComponent.getAll();
const rows = (comps || []).map(c => ({
  des: c.designator,
  value: c.name,
  mfr: c.manufacturerId || c.manufacturer,
  lcsc: c.supplierId,
  fp: c.footprint && c.footprint.name,
  cls: (c.otherProperty && c.otherProperty['JLCPCB Part Class']) || '',
  pname: (c.otherProperty && c.otherProperty['LCSC Part Name']) || '',
  x: Math.round(c.x), y: Math.round(c.y), layer: c.layer,
})).sort((a, b) => a.des.localeCompare(b.des, undefined, { numeric: true }));
return { n: rows.length, rows };
