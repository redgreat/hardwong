await eda.sch_Document.waitForAllDocsConsistent();
const errs = await eda.sch_Drc.check(false, true, false);
const list = Array.isArray(errs) ? errs : [];
const byType = {};
for (const e of list) byType[e.type ?? '?'] = (byType[e.type ?? '?'] || 0) + 1;
const sample = list.slice(0, 60).map(e => `${e.type} | ${e.rule ?? e.code ?? ''} | ${(e.message ?? e.msg ?? JSON.stringify(e)).toString().slice(0, 160)}`);
return { total: list.length, byType, sample, raw: Array.isArray(errs) ? null : errs };
