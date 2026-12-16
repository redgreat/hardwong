const out = {};
for (const lcsc of ['C42431878', 'C2889348', 'C85938', 'C76766', 'C82917', 'C15850', 'C21190']) {
  try {
    const d = await eda.lib_Device.getByLcscIds(lcsc);
    if (!d) { out[lcsc] = null; continue; }
    const g = await eda.lib_Symbol.getGeometry(d.symbolUuid, d.libraryUuid).catch(() => null);
    out[lcsc] = {
      name: d.name, fp: d.footprintName, uuid: d.uuid, lib: d.libraryUuid,
      pins: (g && g.pins || []).map(p => [p.pinNumber, p.pinName, p.x, p.y, p.side]),
      bb: g && g.bodyBBox,
    };
  } catch (e) { out[lcsc] = { err: e.message }; }
}
return out;
