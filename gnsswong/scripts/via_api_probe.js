const fns = [];
for (const k of Object.getOwnPropertyNames(eda.pcb_PrimitiveVia)) fns.push(k);
return { statics: fns, createSrc: eda.pcb_PrimitiveVia.create ? eda.pcb_PrimitiveVia.create.toString().slice(0, 400) : null };
