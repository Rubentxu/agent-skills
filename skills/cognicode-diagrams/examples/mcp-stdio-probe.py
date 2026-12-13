#!/usr/bin/env python3
"""Sonda MCP por stdio contra un CogniCode instalado: initialize + tools/list.

Ejemplo real mínimo de sesión (CGH-260.06): descubre qué publica realmente el
servidor en cada perfil antes de prometer capacidad alguna. No construye
grafos, no llama a herramientas salvo la pedida con --call, y por defecto
arranca el servidor en solo lectura.

Uso:
    python3 examples/mcp-stdio-probe.py --cwd /ruta/al/repo
    python3 examples/mcp-stdio-probe.py --cwd /ruta/al/repo --profile full
    python3 examples/mcp-stdio-probe.py --cwd /ruta/al/repo --profile full \\
        --call get_file_symbols --args-json '{"directory": "/ruta/al/repo", "path": "src/main.rs"}'

La salida es JSON en stdout: servidor, número y nombres de tools por perfil,
y el resultado de la llamada si se pidió. La identidad que el servidor
comunica (`server.version`) es lo que una consulta registrada copiaría en su
campo `basis` (ver references/evidence.md).
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
import threading
import time


class StdioMcp:
    def __init__(self, cwd: str, profile: str, read_only: bool = True):
        cmd = ["cognicode-mcp", "--profile", profile, "-c", cwd]
        if read_only:
            cmd.append("--read-only")
        self.proc = subprocess.Popen(
            cmd, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
            stderr=subprocess.PIPE, text=True, bufsize=1)
        self.lines: list[str] = []
        self.next_id = 1
        for stream in (self.proc.stdout, self.proc.stderr):
            threading.Thread(target=self._drain, args=(stream,), daemon=True).start()

    def _drain(self, stream) -> None:
        for line in stream:
            self.lines.append(line.rstrip())

    def _send(self, obj: dict) -> None:
        self.proc.stdin.write(json.dumps(obj) + "\n")
        self.proc.stdin.flush()

    def request(self, method: str, params: dict, timeout: float = 60.0) -> dict:
        rid = self.next_id
        self.next_id += 1
        self._send({"jsonrpc": "2.0", "id": rid, "method": method, "params": params})
        deadline = time.time() + timeout
        while time.time() < deadline:
            for line in list(self.lines):
                try:
                    msg = json.loads(line)
                except ValueError:
                    continue
                if msg.get("id") == rid:
                    return msg
            time.sleep(0.05)
        raise TimeoutError(f"sin respuesta a {method} en {timeout}s")

    def initialize(self) -> dict:
        resp = self.request("initialize", {
            "protocolVersion": "2024-11-05", "capabilities": {},
            "clientInfo": {"name": "mcp-stdio-probe", "version": "1"}})
        self._send({"jsonrpc": "2.0", "method": "notifications/initialized", "params": {}})
        return resp.get("result", {}).get("serverInfo", {})

    def tools_list(self) -> list[dict]:
        tools, cursor = [], None
        while True:
            params = {"cursor": cursor} if cursor else {}
            result = self.request("tools/list", params).get("result", {})
            tools.extend(result.get("tools", []))
            cursor = result.get("nextCursor")
            if not cursor:
                return tools

    def call(self, name: str, arguments: dict, timeout: float = 120.0) -> dict:
        return self.request("tools/call", {"name": name, "arguments": arguments}, timeout)

    def close(self) -> None:
        try:
            self.request("shutdown", {}, timeout=5)
            self.proc.stdin.close()
        except Exception:
            pass
        try:
            self.proc.wait(timeout=5)
        except Exception:
            self.proc.kill()


def probe_profile(cwd: str, profile: str, call: str | None, args: dict) -> dict:
    mcp = StdioMcp(cwd, profile)
    try:
        server = mcp.initialize()
        tools = mcp.tools_list()
        out: dict = {"profile": profile, "server": server,
                     "tool_count": len(tools),
                     "tools": [t.get("name") for t in tools]}
        if call:
            out["call"] = {"tool": call, "response": mcp.call(call, args)}
        return out
    finally:
        mcp.close()


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cwd", required=True, help="workspace que se pasa al servidor con -c")
    parser.add_argument("--profile", default="all", choices=["default", "full", "all"])
    parser.add_argument("--call", help="herramienta a invocar tras tools/list (solo con --profile full o default)")
    parser.add_argument("--args-json", default="{}", help="argumentos JSON para --call")
    ns = parser.parse_args()
    profiles = ["default", "full"] if ns.profile == "all" else [ns.profile]
    args = json.loads(ns.args_json)
    results = [probe_profile(ns.cwd, p, ns.call, args) for p in profiles]
    print(json.dumps(results[0] if len(results) == 1 else results, indent=1, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
