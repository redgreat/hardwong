"""Thin CLI bridge to the kicad-mcp stdio server.

Usage:
  python mcp_call.py list [substring]
  python mcp_call.py schema <tool>
  python mcp_call.py call <tool> '<json args>'
  python mcp_call.py call <tool> @args.json
"""
import json
import sys

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

SERVER = StdioServerParameters(
    command=r"D:\wangcw\Documents\github\kicad-mcp\.venv\Scripts\python.exe",
    args=["-m", "kicad_mcp", "--root", r"D:\wangcw\Documents\github\hardwong"],
    env={
        "KICAD_MCP_KICAD_ROOT": r"E:\Program Files\KiCad\10.0",
        "KICAD_MCP_FREEROUTING": r"C:\Users\wangcw\AppData\Local\kicad-mcp\freerouting\2.6.0\freerouting-cli.exe",
        "SystemRoot": r"C:\Windows",
        "PATH": r"E:\Program Files\KiCad\10.0\bin;C:\Windows\system32;C:\Windows",
    },
)


def dump(result):
    import base64
    import os
    import tempfile

    for idx, block in enumerate(result.content):
        text = getattr(block, "text", None)
        if text is not None:
            print(text)
            continue
        data = getattr(block, "data", None)
        if data is not None:
            mime = getattr(block, "mime_type", "image/png") or "image/png"
            ext = {"image/png": ".png", "image/jpeg": ".jpg"}.get(mime, ".bin")
            out = os.path.join(tempfile.gettempdir(), "mcp_block_%d%s" % (idx, ext))
            with open(out, "wb") as fh:
                fh.write(base64.b64decode(data))
            print("[image saved] %s" % out)
            continue
        print(json.dumps(getattr(block, "model_dump", lambda: block)(), ensure_ascii=False, default=str))


async def main(argv):
    mode = argv[1] if len(argv) > 1 else "list"
    async with stdio_client(SERVER) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            if mode == "list":
                needle = argv[2].lower() if len(argv) > 2 else ""
                tools = (await session.list_tools()).tools
                for t in tools:
                    if needle and needle not in t.name.lower() and needle not in (t.description or "").lower():
                        continue
                    print("%-42s %s" % (t.name, (t.description or "").split("\n")[0][:110]))
                print("-- total %d (showing filter=%r)" % (len(tools), needle))
            elif mode == "schema":
                tools = (await session.list_tools()).tools
                for t in tools:
                    if t.name == argv[2]:
                        print(json.dumps(getattr(t, "input_schema", None), ensure_ascii=False, indent=2))
                        return 0
                print("no such tool: %s" % argv[2], file=sys.stderr)
                return 2
            elif mode == "call":
                raw = argv[3] if len(argv) > 3 else "{}"
                if raw.startswith("@"):
                    with open(raw[1:], encoding="utf-8-sig") as fh:
                        raw = fh.read()
                try:
                    args = json.loads(raw)
                except ValueError as exc:
                    print("bad JSON arguments: %s\nraw=%r" % (exc, raw), file=sys.stderr)
                    return 2
                result = await session.call_tool(argv[2], args)
                print("is_error=%s" % getattr(result, "is_error", None))
                dump(result)
            else:
                print(__doc__)
                return 2
    return 0


if __name__ == "__main__":
    import anyio

    sys.stdout.reconfigure(encoding="utf-8")
    try:
        rc = anyio.run(main, sys.argv)
    except Exception as exc:  # anyio wraps failures in ExceptionGroup; report the root cause
        while type(exc).__name__ == "ExceptionGroup" and getattr(exc, "exceptions", None):
            exc = exc.exceptions[0]
        print("ERROR %s: %s" % (type(exc).__name__, exc), file=sys.stderr)
        rc = 1
    sys.exit(rc)
