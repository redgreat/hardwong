import http from 'node:http';
import { readFile, appendFile } from 'node:fs/promises';

function argValue(name, fallback) {
  const i = process.argv.indexOf(name);
  return i >= 0 ? process.argv[i + 1] : fallback;
}
const job = argValue('--job', 'autoroute-1');
const intervalMs = Number(argValue('--interval-ms', '120000'));
const maxHours = Number(argValue('--max-hours', '3'));
const logPath = argValue('--log', `backups/${job}-monitor.log`);

function requestJson({ port, path, method = 'GET', payload = null, timeout = 5000 }) {
  return new Promise((resolvePromise, rejectPromise) => {
    const data = payload == null ? null : JSON.stringify(payload);
    const req = http.request({
      host: '127.0.0.1', port, path, method,
      headers: data ? { 'Content-Type': 'application/json', 'Content-Length': Buffer.byteLength(data) } : {},
    }, (res) => {
      let body = '';
      res.setEncoding('utf8');
      res.on('data', c => { body += c; });
      res.on('end', () => {
        try {
          const json = body ? JSON.parse(body) : null;
          if ((res.statusCode || 500) >= 400) rejectPromise(new Error(json?.error || `HTTP ${res.statusCode}`));
          else resolvePromise(json);
        } catch (e) { rejectPromise(e); }
      });
    });
    req.setTimeout(timeout, () => req.destroy(new Error(`timeout after ${timeout}ms`)));
    req.on('error', rejectPromise);
    if (data) req.write(data);
    req.end();
  });
}

async function findBridge() {
  for (let port = 49620; port <= 49629; port++) {
    try {
      const health = await requestJson({ port, path: '/health', timeout: 700 });
      if (health?.service === 'easyeda-bridge') return { port, health };
    } catch {}
  }
  return null;
}

const edaSource = await readFile('scripts/route_result.js', 'utf8');
const code = `const __CLI__ = { args: ${JSON.stringify({ job}) } };\n${edaSource}`;
const started = Date.now();
let consecutiveErrors = 0;

async function tick() {
  const at = new Date().toISOString();
  let row;
  try {
    const bridge = await findBridge();
    if (!bridge) throw new Error('bridge offline');
    const resp = await requestJson({ port: bridge.port, path: '/execute', method: 'POST', payload: { code }, timeout: 30000 });
    if (!resp.success) throw new Error(resp.error || 'EDA execute failed');
    row = { at, ok: true, result: resp.result };
    consecutiveErrors = 0;
  } catch (e) {
    consecutiveErrors++;
    row = { at, ok: false, error: e.message, consecutiveErrors };
  }
  await appendFile(logPath, JSON.stringify(row) + '\n', 'utf8');
  console.log(JSON.stringify(row));
  const state = row?.result?.status?.state;
  if (state && state !== 'running') return true;
  if (Date.now() - started > maxHours * 3600_000) return true;
  return false;
}

while (true) {
  if (await tick()) break;
  await new Promise(r => setTimeout(r, intervalMs));
}
