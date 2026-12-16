const comps = await eda.pcb_PrimitiveComponent.getAll();
return { n: (comps || []).length, designators: (comps || []).map(c => c.getState_Designator()).sort() };
