const tab = await eda.dmt_EditorControl.openDocument('77cc17c5bb230893').catch(() => null);
if (tab) await eda.dmt_EditorControl.waitForDocumentReady(tab);
const job = await eda.pcb_AutoRouter.start({ strategy: 'completion', clearExisting: false }).catch(async () => await eda.pcb_AutoRouter.start());
return { job };
