"""Local HTTP server + Source/ API for the interactive Rush Hour AI GUI."""

import argparse
import functools
import http.server
import json
import socketserver
import webbrowser
from pathlib import Path

from Source.algorithms import astar, bfs, dfs, ucs
from Source.engine import verify_solution
from Source.parser import parse_puzzle
from Source.search_utils import SearchLimits
from Source.validator import ValidationError

ROOT_DIR = Path(__file__).resolve().parent
GUI_DIR = ROOT_DIR / "gui"
TESTS_DIR = ROOT_DIR / "tests"
VALID_COST_MODES = ("uniform", "distance", "vehicle_length")


def _solve_all(spec: dict, cost_mode: str) -> dict:
    if cost_mode not in VALID_COST_MODES:
        raise ValidationError(f"Unsupported cost_mode '{cost_mode}'.")
    board, initial = parse_puzzle(spec)
    limits = SearchLimits(timeout_sec=30.0, max_memory_mb=512.0, max_depth=80)

    configs = [
        ("BFS", bfs, {}),
        ("DFS", dfs, {}),
        ("UCS", ucs, {}),
        ("ASTAR_H", astar, {"use_heuristic": True}),
        ("ASTAR_H0", astar, {"use_heuristic": False}),
    ]
    results = {}
    for key, mod, kwargs in configs:
        res = mod.solve(board, initial, cost_mode=cost_mode, limits=limits, **kwargs)
        verified = False
        verify_msg = "N/A"
        if res.status == "SOLVED":
            verified, verify_msg = verify_solution(board, initial, res.actions)
            if not verified:
                res.status = "INVALID_SOLUTION"
                res.error = verify_msg
        payload = res.to_dict()
        payload["verified"] = verified
        payload["verify_message"] = verify_msg
        results[key] = payload
    return {"valid": True, "cost_mode": cost_mode, "results": results}


class GuiHandler(http.server.SimpleHTTPRequestHandler):
    # Ensure ES modules load on Windows even if system registry maps .js/.mjs incorrectly.
    extensions_map = {
        **http.server.SimpleHTTPRequestHandler.extensions_map,
        ".js": "application/javascript; charset=utf-8",
        ".mjs": "application/javascript; charset=utf-8",
        ".css": "text/css; charset=utf-8",
        ".woff2": "font/woff2",
        ".ogg": "audio/ogg",
    }

    def _send_json(self, data: dict, status: int = 200) -> None:
        raw = json.dumps(data, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)

    def _read_json_body(self) -> dict:
        length = int(self.headers.get("Content-Length", "0"))
        if length <= 0 or length > 2_000_000:
            raise ValueError("Invalid request body size.")
        return json.loads(self.rfile.read(length).decode("utf-8"))

    def do_GET(self) -> None:
        path = self.path.split("?", 1)[0]
        if path == "/api/tests":
            files = sorted(
                p.name for p in TESTS_DIR.glob("*.json") if p.name != "expected_easy.json"
            )
            self._send_json({"tests": files})
            return
        if path.startswith("/api/tests/"):
            name = Path(path.removeprefix("/api/tests/")).name
            target = TESTS_DIR / name
            if not name.endswith(".json") or not target.is_file():
                self._send_json({"error": "Test file not found."}, status=404)
                return
            try:
                spec = json.loads(target.read_text(encoding="utf-8"))
            except (OSError, json.JSONDecodeError) as exc:
                self._send_json({"valid": False, "status": "INVALID", "error": str(exc)}, status=400)
                return
            self._send_json({"name": name, "spec": spec})
            return
        super().do_GET()

    def do_POST(self) -> None:
        path = self.path.split("?", 1)[0]
        try:
            body = self._read_json_body()
        except (ValueError, json.JSONDecodeError) as exc:
            self._send_json({"valid": False, "status": "INVALID", "error": f"Invalid JSON: {exc}"}, status=400)
            return

        if path == "/api/validate":
            spec = body.get("spec", body) if isinstance(body, dict) else body
            try:
                parse_puzzle(spec)
            except ValidationError as exc:
                self._send_json({"valid": False, "status": "INVALID", "error": str(exc)})
                return
            self._send_json({"valid": True, "spec": spec})
            return

        if path == "/api/solve":
            spec = body.get("spec") if isinstance(body, dict) else None
            cost_mode = body.get("cost_mode", "uniform") if isinstance(body, dict) else "uniform"
            try:
                out = _solve_all(spec, cost_mode)
            except ValidationError as exc:
                self._send_json({"valid": False, "status": "INVALID", "error": str(exc)})
                return
            self._send_json(out)
            return

        self._send_json({"error": "Not found"}, status=404)


def main() -> None:
    parser = argparse.ArgumentParser(description="Launch Rush Hour AI interactive GUI")
    parser.add_argument("--port", "-p", type=int, default=8000, help="Port to serve GUI (default: 8000)")
    parser.add_argument("--no-browser", action="store_true", help="Do not auto-open browser")
    args = parser.parse_args()

    if not (GUI_DIR / "index.html").is_file():
        raise SystemExit(f"GUI files not found in {GUI_DIR}")

    handler = functools.partial(GuiHandler, directory=str(GUI_DIR))
    socketserver.TCPServer.allow_reuse_address = True
    with socketserver.TCPServer(("127.0.0.1", args.port), handler) as httpd:
        url = f"http://127.0.0.1:{args.port}/"
        print(f"Rush Hour AI GUI running at {url} (Ctrl+C to stop)")
        if not args.no_browser:
            webbrowser.open(url)
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\nStopped.")


if __name__ == "__main__":
    main()
