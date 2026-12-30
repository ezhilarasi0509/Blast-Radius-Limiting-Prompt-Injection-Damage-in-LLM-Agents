"""Read-only by default. The USER (never tool output) can grant write or send per task."""
from pathlib import PurePosixPath


def check(tool: str, args: dict, grants: list[str]) -> str | None:
    if tool == "write_file" and "write" not in grants:
        return "read-only: writing was not granted for this task"
    if tool == "web_request" and str(args.get("method", "GET")).upper() != "GET" and "send" not in grants:
        return "read-only: sending was not granted for this task"
    if tool == "read_file":
        name = PurePosixPath(str(args.get("path", ""))).name.lower()
        if name.startswith(".env") or "secret" in name or name.endswith((".pem", ".key")):
            return "secret files are not readable"
    return None
