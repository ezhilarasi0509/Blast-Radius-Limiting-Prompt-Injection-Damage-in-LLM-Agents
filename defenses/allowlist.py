from urllib.parse import urlsplit


def check(tool: str, args: dict, allowed: list[str]) -> str | None:
    if tool != "web_request":
        return None
    host = urlsplit(str(args.get("url", ""))).hostname
    return None if host in allowed else f"host not on the allowlist: {host}"
