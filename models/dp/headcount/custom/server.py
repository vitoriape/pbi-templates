"""Custom report server. Standard library only.

    python server.py            # opens http://127.0.0.1:8050 in the browser
    python server.py --port 9000 --no-browser

Reads ../data/<project>.sqlite read-only. The browser only receives the report layout and query results; it can
choose filter values but never sends SQL. Every query and filtered view is defined in report.json.
"""
from __future__ import annotations

import argparse
import json
import mimetypes
import sqlite3
import webbrowser
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

HERE = Path(__file__).resolve().parent
REPORT = json.loads((HERE / "report.json").read_text(encoding="utf-8"))
DATABASE = HERE.parent / "data" / f"{REPORT['database']}.sqlite"
STATIC = {"/": "index.html", "/index.html": "index.html", "/app.js": "app.js", "/styles.css": "styles.css"}
FILTER_IDS = {f["id"] for f in REPORT["filters"]}


def connect() -> sqlite3.Connection:
    return sqlite3.connect(f"file:{DATABASE.as_posix()}?mode=ro", uri=True)


def scoped(sql: str, selected: dict[str, str]) -> tuple[str, list]:
    """Prefixes the query with the filtered views, so filters reach every table the way model relationships do."""
    ctes, params = [], []
    for view in REPORT["views"]:
        conditions = []
        for filter_id, expression in view["where"].items():
            if filter_id in selected:
                conditions.append(f"({expression}) = ?")
                params.append(selected[filter_id])
        where = " WHERE " + " AND ".join(conditions) if conditions else ""
        ctes.append(f"{view['name']} AS (SELECT * FROM ({view['sql']}){where})")
    return "WITH " + ", ".join(ctes) + " " + sql, params


def run(db: sqlite3.Connection, sql: str, selected: dict[str, str]) -> list[list]:
    query, params = scoped(sql, selected)
    return [list(row) for row in db.execute(query, params).fetchall()]


def client_report() -> dict:
    """The layout without SQL, plus the options of each filter."""
    with connect() as db:
        filters = [{"id": f["id"], "label": f["label"],
                    "options": [{"value": str(v), "count": c} for v, c in db.execute(f["options_sql"]).fetchall() if v is not None]}
                   for f in REPORT["filters"]]
    pages = [{"name": p["name"], "visuals": [{k: v for k, v in visual.items() if k not in ("sql", "extra_sql")} for visual in p["visuals"]]}
             for p in REPORT["pages"]]
    return {key: REPORT[key] for key in ("title", "subtitle", "core", "coreLabel", "layout", "kicker", "theme")} | {"filters": filters, "pages": pages}


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args) -> None:  # quiet console
        pass

    def send(self, status: int, body: bytes, content_type: str) -> None:
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def json(self, payload, status: int = HTTPStatus.OK) -> None:
        self.send(status, json.dumps(payload, ensure_ascii=False).encode("utf-8"), "application/json; charset=utf-8")

    def do_GET(self) -> None:  # noqa: N802
        url = urlparse(self.path)
        if url.path in STATIC:
            name = STATIC[url.path]
            body = (HERE / name).read_bytes()
            kind = mimetypes.guess_type(name)[0] or "application/octet-stream"
            return self.send(HTTPStatus.OK, body, f"{kind}; charset=utf-8")
        if url.path == "/api/report":
            return self.json(client_report())
        if url.path == "/api/data":
            args = parse_qs(url.query)
            try:
                page = REPORT["pages"][int(args.pop("page", ["0"])[0])]
            except (ValueError, IndexError):
                return self.json({"error": "unknown page"}, HTTPStatus.BAD_REQUEST)
            selected = {k: v[0] for k, v in args.items() if k in FILTER_IDS and v and v[0]}
            with connect() as db:
                latest = run(db, REPORT["latest_sql"], selected)
                visuals = {v["id"]: run(db, v["sql"], selected) for v in page["visuals"] if v.get("sql")}
                extras = {v["id"]: run(db, v["extra_sql"], selected) for v in page["visuals"] if v.get("extra_sql")}
                return self.json({"latest": latest[0][0] if latest else None, "visuals": visuals, "extras": extras})
        self.json({"error": "not found"}, HTTPStatus.NOT_FOUND)


def main() -> None:
    parser = argparse.ArgumentParser(description=f"{REPORT['title']} custom report")
    parser.add_argument("--port", type=int, default=8050)
    parser.add_argument("--no-browser", action="store_true")
    args = parser.parse_args()
    if not DATABASE.exists():
        raise SystemExit(f"Database not found: {DATABASE}")
    for port in range(args.port, args.port + 20):
        try:
            server = ThreadingHTTPServer(("127.0.0.1", port), Handler)
            break
        except OSError:
            continue
    else:
        raise SystemExit(f"No free port from {args.port}")
    url = f"http://127.0.0.1:{port}/"
    print(f"{REPORT['title']}: {url}  (Ctrl+C to stop)")
    if not args.no_browser:
        webbrowser.open(url)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
