const rules = await eda.pcb_DesignRule.getAll().catch(e => null);
if (!rules) return { err: 'no api' };
return (rules || []).filter(r => /POWER|TRACK/i.test(r.name || '')).map(r => ({ name: r.name, json: JSON.stringify(r).slice(0, 500) }));
