const ctx = { projectId: '827c482d5938e97627a0d27ef81e5a493f5af9f342915fb43b3c91842625c772', schematicName: 'Schematic2', pageName: 'P1' };
const val = { R1: '10k', R2: '10k', R3: '10k', R4: '10k', R5: '10k', R6: '6.8k', R7: '1k', R8: '5.1k', R9: '5.1k', R10: '1k', R11: '1k', R12: '1k', R13: '1k', R14: '1k', BT2: 'MS421R', D1: 'Red', D2: 'Red', D3: 'Red', D4: 'Red', C1: '1uF', C2: '10uF', C3: '10uF', C4: '10uF', C5: '100nF', C6: '10uF', C7: '22uF', C8: '10uF', C9: '22uF', C10: '22uF', C11: '1uF', C12: '1uF', C13: '1uF', C14: '100nF', C15: '100nF', C16: '100nF', C17: '100nF', C18: '100nF', C19: '10uF', C20: '100nF', SW1: 'BOOT', SW2: 'RESET', SW3: 'PWR' };
const res = {};
for (const [ref, v] of Object.entries(val)) {
  const cur = await eda.sch_SourcePrimitiveComponent.get({ ...ctx, designator: ref });
  const primitiveId = cur?.value?.primitiveId;
  if (!primitiveId) { res[ref] = 'no id ' + JSON.stringify(cur?.error ?? null); continue; }
  const r = await eda.sch_SourcePrimitiveComponent.update({ ...ctx, primitiveId, properties: { Value: v } });
  res[ref] = r?.ok === false ? JSON.stringify(r.error) : 'ok';
}
return res;
