const tab = await eda.dmt_EditorControl.openDocument('77cc17c5bb230893').catch(() => null);
if (tab) await eda.dmt_EditorControl.waitForDocumentReady(tab);
const strs = await eda.pcb_PrimitiveString.getAll();
const s = strs[0];
const proto = [];
let o = s;
while (o && o !== Object.prototype) { proto.push(...Object.getOwnPropertyNames(o)); o = Object.getPrototypeOf(o); }
return { own: Object.keys(s).filter(k=>typeof s[k]==='function'), proto: [...new Set(proto)].filter(k=>typeof s[k]==='function') };
