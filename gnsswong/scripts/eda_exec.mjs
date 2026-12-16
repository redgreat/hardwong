#!/usr/bin/env node
import { readFile } from 'node:fs/promises';
import { resolve } from 'node:path';
import http from 'node:http';
import process from 'node:process';

const PORT_START = 49620;
const PORT_END = 49629;
const SERVICE_ID = 'easyeda-bridge';
const DEFAULT_TIMEOUT_MS = 35_000;

function usage() {
  console.log(`Usage:
  node scripts/eda_exec.mjs --health
  node scripts/eda_exec.mjs scripts/pre_route_check.js
  node scripts/eda_exec.mjs --code "return await eda.dmt_Project.getCurrentProjectInfo();"

Options:
  --project <name>       Expected EDA project name (default: gnsswong)
  --no-project-guard     Do not check the active project before executing
  --window <windowId>    Execute on a specific connected EDA window
  --timeout <ms>         HTTP timeout (default: ${DEFAULT_TIMEOUT_MS})
  --args <json>          JSON object exposed to EDA scripts as __CLI__.args
`);
}

function requestJson({ port, path, method = 'GET', payload = null, timeout = DEFAULT_TIMEOUT_MS }) {
  return new Promise((resolvePromise, rejectPromise) => {
    const data = payload == null ? null : JSON.stringify(payload);
    const req = http.request({
      host: '127.0.0.1',
      port,
      path,
      method,
      headers: data ? {
        'Content-Type': 'application/json',
        'Content-Length': Buffer.byteLength(data),
      } : {},
    }, (res) => {
      let body = '';
      res.setEncoding('utf8');
      res.on('data', (chunk) => { body += chunk; });
      res.on('end', () => {
        let json = null;
        try {
          json = body ? JSON.parse(body) : null;
        } catch {
          json = { error: body };
        }
        if ((res.statusCode || 500) >= 400) {
          const err = new Error(json?.error || `HTTP ${res.statusCode}`);
          err.statusCode = res.statusCode;
          err.body = json;
          rejectPromise(err);
          return;
        }
        resolvePromise(json);
      });
    });
    req.setTimeout(timeout, () => {
      req.destroy(new Error(`request timed out after ${timeout}ms`));
    });
    req.on('error', rejectPromise);
    if (data) req.write(data);
    req.end();
  });
}

async function findBridge() {
  for (let port = PORT_START; port <= PORT_END; port++) {
    try {
      const health = await requestJson({ port, path: '/health', timeout: 700 });
      if (health?.service === SERVICE_ID) return { port, health };
    } catch {
    }
  }
  return null;
}

function errorText(err) {
  return err?.body?.error || err?.message || String(err);
}

async function execute(port, code, windowId, timeout) {
  const payload = { code };
  if (windowId) payload.windowId = windowId;
  return requestJson({ port, path: '/execute', method: 'POST', payload, timeout });
}

function parseArgs(argv) {
  const out = {
    healthOnly: false,
    code: null,
    file: null,
    project: 'gnsswong',
    guardProject: true,
    windowId: null,
    timeout: DEFAULT_TIMEOUT_MS,
    argsJson: null,
    help: false,
  };
  const positional = [];
  for (let i = 0; i < argv.length; i++) {
    const arg = argv[i];
    if (arg === '--help' || arg === '-h') out.help = true;
    else if (arg === '--health') out.healthOnly = true;
    else if (arg === '--no-project-guard') out.guardProject = false;
    else if (arg === '--code') out.code = argv[++i];
    else if (arg.startsWith('--code=')) out.code = arg.slice('--code='.length);
    else if (arg === '--project') out.project = argv[++i];
    else if (arg.startsWith('--project=')) out.project = arg.slice('--project='.length);
    else if (arg === '--window') out.windowId = argv[++i];
    else if (arg.startsWith('--window=')) out.windowId = arg.slice('--window='.length);
    else if (arg === '--timeout') out.timeout = Number(argv[++i]);
    else if (arg.startsWith('--timeout=')) out.timeout = Number(arg.slice('--timeout='.length));
    else if (arg === '--args') out.argsJson = argv[++i];
    else if (arg.startsWith('--args=')) out.argsJson = arg.slice('--args='.length);
    else positional.push(arg);
  }
  if (!out.file && positional.length) out.file = positional[0];
  if (!Number.isFinite(out.timeout) || out.timeout <= 0) out.timeout = DEFAULT_TIMEOUT_MS;
  return out;
}

async function main() {
  const args = parseArgs(process.argv.slice(2));
  if (args.help) {
    usage();
    return;
  }
  if (!args.healthOnly && !args.code && !args.file) {
    usage();
    process.exitCode = 1;
    return;
  }

  const bridge = await findBridge();
  if (!bridge) {
    console.error(`No ${SERVICE_ID} found on ports ${PORT_START}-${PORT_END}.`);
    console.error('Start it with: npm run eda:server');
    process.exitCode = 2;
    return;
  }

  const { port, health } = bridge;
  if (args.healthOnly) {
    console.log(JSON.stringify({ ...health, port }, null, 2));
    if (!health.edaConnected) process.exitCode = 2;
    return;
  }

  if (!health.edaConnected) {
    console.error(`Bridge is running on port ${port}, but no EDA window is connected.`);
    console.error('In JLCEDA Pro, enable/open the run-api-gateway extension and choose reconnect if needed.');
    process.exitCode = 2;
    return;
  }

  if (args.guardProject) {
    try {
      const guardResp = await execute(
        port,
        'const p = await eda.dmt_Project.getCurrentProjectInfo(); return p ? { friendlyName: p.friendlyName, uuid: p.uuid } : null;',
        args.windowId,
        args.timeout,
      );
      const info = guardResp.result;
      if (!info?.friendlyName) throw new Error('no project is currently open');
      if (info.friendlyName !== args.project) {
        throw new Error(`current project is ${JSON.stringify(info.friendlyName)}, expected ${JSON.stringify(args.project)}`);
      }
    } catch (err) {
      console.error(`Project guard failed: ${errorText(err)}`);
      console.error('Open the correct project in JLCEDA Pro, or pass --project <name> / --no-project-guard.');
      process.exitCode = 3;
      return;
    }
  }

  let code = args.code;
  if (!code) code = await readFile(resolve(args.file), 'utf8');
  if (args.argsJson != null) {
    let cliArgs;
    try {
      cliArgs = JSON.parse(args.argsJson);
    } catch (err) {
      console.error(`Invalid --args JSON: ${err.message}`);
      process.exitCode = 1;
      return;
    }
    code = `const __CLI__ = { args: ${JSON.stringify(cliArgs)} };\n${code}`;
  }

  try {
    const resp = await execute(port, code, args.windowId, args.timeout);
    if (!resp.success) throw new Error(resp.error || 'EDA execute failed');
    console.log(JSON.stringify(resp.result ?? null, null, 2));
  } catch (err) {
    console.error(`EDA execute failed: ${errorText(err)}`);
    process.exitCode = 4;
  }
}

main().catch((err) => {
  console.error(errorText(err));
  process.exitCode = 1;
});
