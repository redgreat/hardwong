const tab = await eda.dmt_EditorControl.openDocument('77cc17c5bb230893').catch(() => null);
if (tab) await eda.dmt_EditorControl.waitForDocumentReady(tab);
const src = await eda.sys_FileManager.getDocumentSource();
if (!src || typeof src !== 'string') throw new Error('getDocumentSource returned no PCB source');
if (!src.includes('"type":"DOCHEAD"')) throw new Error('document source does not look like eprj3/epcb2 source');
const uri = 'D:/wangcw/Documents/github/hardwong/low-cost-gps-tracker/gnsswong/pcb/gnsswong.epcb2';
const ok = await eda.sys_FileSystem.saveFileToFileSystem(uri, new Blob([src], { type: 'text/plain' }), undefined, true);
if (!ok) throw new Error('saveFileToFileSystem returned false');
return { exported: uri, bytes: new Blob([src]).size, chars: src.length, head: src.slice(0, 80) };
