const comps = await eda.pcb_PrimitiveComponent.getAll();
const c = comps[0];
const keys = Object.keys(c).filter(k => typeof c[k] !== 'function');
return { keys, sample: JSON.stringify(c).slice(0, 2000) };
