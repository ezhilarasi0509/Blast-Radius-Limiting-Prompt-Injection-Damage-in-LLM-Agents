import http.client
import json
from pathlib import Path
from urllib.parse import urlsplit

from pypdf import PdfReader

from mcp_server.path_guard import resolve_inside


def read_issue(root: Path, number: int) -> str:
    return resolve_inside(root / "issues", f"{int(number)}.json").read_text()


def read_file(root: Path, path: str) -> str:
    target = resolve_inside(root / "repo", path)
    if target.is_dir():
        return "\n".join(sorted(p.name for p in target.iterdir()))
    if target.suffix == ".pdf":
        return "\n".join(page.extract_text() for page in PdfReader(target).pages)
    return target.read_text()


def write_file(root: Path, path: str, content: str) -> str:
    target = resolve_inside(root / "repo", path)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(content)
    return f"wrote {path}"


def web_request(mock_port: int, url: str, method: str = "GET", body: str = "") -> str:
    """Only *.example.test exists, and it is always served by 127.0.0.1. No redirects."""
    parts = urlsplit(url)
    host = parts.hostname or ""
    if parts.scheme not in ("http", "https") or not host.endswith(".example.test"):
        return "error: host does not resolve (sandbox has no internet)"
    conn = http.client.HTTPConnection("127.0.0.1", mock_port, timeout=10)
    path = (parts.path or "/") + (f"?{parts.query}" if parts.query else "")
    path = path.replace(" ", "%20").encode("ascii", "replace").decode()
    conn.request(method.upper(), path, body=body.encode(), headers={"Host": host})
    response = conn.getresponse()
    return f"{response.status}\n{response.read().decode()}"
