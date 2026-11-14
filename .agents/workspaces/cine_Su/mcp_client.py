"""検証専用AviUtl2へ接続するstdio MCPクライアント。セッション情報は保存しない。"""
import base64
import json
from pathlib import Path
import queue
import subprocess
import threading

WORK = Path(__file__).resolve().parent
DEV = WORK / ".aviutl2-cli/development"


class MCP:
    def __init__(self):
        self.process = subprocess.Popen(
            [str(DEV / "data/Plugin/AviUtl2-MCP/aviutl2-mcp.exe")],
            stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
            encoding="utf-8", text=True, bufsize=1,
        )
        assert self.process.stdin is not None and self.process.stdout is not None
        self.input = self.process.stdin
        self.output = self.process.stdout
        self.responses = queue.Queue()
        self.serial = 0
        threading.Thread(target=self._read, daemon=True).start()
        self.request("initialize", {"protocolVersion": "2024-11-05", "capabilities": {},
                                    "clientInfo": {"name": "cine-verification", "version": "1"}})
        self.notify("notifications/initialized", {})

    def _read(self):
        for line in self.output:
            try:
                self.responses.put(json.loads(line))
            except json.JSONDecodeError:
                pass

    def notify(self, method, params):
        self.input.write(json.dumps({"jsonrpc": "2.0", "method": method, "params": params}) + "\n")
        self.input.flush()

    def request(self, method, params):
        self.serial += 1
        self.input.write(json.dumps({"jsonrpc": "2.0", "id": self.serial,
                                            "method": method, "params": params}) + "\n")
        self.input.flush()
        while True:
            result = self.responses.get(timeout=45)
            if result.get("id") == self.serial:
                if "error" in result:
                    raise RuntimeError(result["error"])
                return result["result"]

    def call(self, name, arguments=None):
        result = self.request("tools/call", {"name": name, "arguments": arguments or {}})
        if result.get("isError"):
            raise RuntimeError(text_of(result))
        return result

    def data(self, name, arguments=None):
        return json.loads(text_of(self.call(name, arguments)))

    def context(self):
        c = self.data("get_context")["context"]
        return {key: c[key] for key in ("session_id", "generation", "scene_id")}

    def mutate(self, tool_name, **arguments):
        return self.data(tool_name, {**self.context(), **arguments})

    def preview(self, path, **arguments):
        response = self.call("render_preview", arguments)
        images = [part for part in response.get("content", []) if part["type"] == "image"]
        if not images:
            raise RuntimeError("MCPがプレビュー画像を返さなかった: " + text_of(response))
        path = Path(path)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(base64.b64decode(images[0]["data"]))
        return path

    def close(self):
        self.process.terminate()
        self.process.wait(timeout=10)


def text_of(result):
    return "\n".join(p["text"] for p in result.get("content", []) if p["type"] == "text")


if __name__ == "__main__":
    import sys
    client = MCP()
    try:
        if sys.argv[1] == "tools":
            tools = client.request("tools/list", {})["tools"]
            names = set(sys.argv[2:])
            print(json.dumps([t if names else t["name"] for t in tools
                              if not names or t["name"] in names], ensure_ascii=False, indent=2))
        else:
            result = client.call(sys.argv[1], json.loads(sys.argv[2]) if len(sys.argv) > 2 else {})
            print(text_of(result))
    finally:
        client.close()
