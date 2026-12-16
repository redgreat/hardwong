const pages = await eda.dmt_Schematic.getAllSchematicPagesInfo();
const pg = (pages || []).find(p => p.name === 'P1' && p.parentSchematicUuid === 'b402dfb684414985');
if (pg) await eda.dmt_EditorControl.openDocument(pg.uuid);
await eda.sch_Document.waitForAllDocsConsistent();
const nl = await eda.sch_Netlist.getNetlist('Protel2');
const blocks = (nl || '').split(/\r?\n\(\r?\n/).slice(1);
const out = [];
for (const b of blocks) {
  const lines = b.split(/\r?\n/).map(s => s.trim()).filter(Boolean);
  const name = lines[0];
  const pins = lines.slice(1).filter(s => s.includes('-') && s.includes(' '));
  const short = pins.map(s => {
    const m = s.match(/^([A-Z]+\d+)-(\S+) (.*?) (Passive|Input|Output|Bidirectional|Power|Undefined)$/);
    if (!m) return s;
    const pinName = m[3].split('-').pop();
    return m[1] + '.' + (m[2].match(/^[0-9A-Z]+$/) && pinName !== m[2] ? pinName : m[2]) ;
  });
  out.push(name + ' (' + pins.length + '): ' + (name === 'GND' ? '[GND pins hidden]' : short.join(' ')));
}
return out.join('\n');
