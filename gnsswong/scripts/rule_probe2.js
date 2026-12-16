for (const k of Object.keys(eda)) if (/drc|rule/i.test(k)) return { keys: k };
return { none: Object.keys(eda).slice(0, 40) };
