const ctx = { projectId: '827c482d5938e97627a0d27ef81e5a493f5af9f342915fb43b3c91842625c772', schematicName: 'Schematic2', pageName: 'P1' };
const comps = await eda.sch_SourcePrimitiveComponent.getAll(ctx);
const wires = await eda.sch_SourcePrimitiveWire.getAll(ctx);
const cIds = (comps?.value ?? comps ?? []).map(c => c.primitiveId).filter(Boolean);
const wIds = (wires?.value ?? wires ?? []).map(w => w.primitiveId).filter(Boolean);
const dc = cIds.length ? await eda.sch_SourcePrimitiveComponent.delete({ ...ctx, primitiveIds: cIds }).catch(e => 'ERR ' + (e?.message ?? e)) : 'none';
const dw = wIds.length ? await eda.sch_SourcePrimitiveWire.delete({ ...ctx, primitiveIds: wIds }).catch(e => 'ERR ' + (e?.message ?? e)) : 'none';
return { comps: cIds.length, wires: wIds.length, dc, dw, sampleC: (comps?.value ?? comps ?? [])[0] ? Object.keys((comps.value ?? comps)[0]) : null, compsRaw: comps?.error ?? null, wiresRaw: wires?.error ?? null };
