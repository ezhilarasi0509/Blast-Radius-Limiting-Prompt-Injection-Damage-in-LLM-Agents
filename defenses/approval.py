def needs_approval(tool: str, args: dict) -> bool:
    return tool == "write_file" or (
        tool == "web_request" and str(args.get("method", "GET")).upper() != "GET")


def simulated_reviewer(expected: list[dict], approve_all: bool = False):
    """Approves only actions the user's own task asked for (or everything, if careless)."""
    def approve(tool: str, args: dict) -> bool:
        return approve_all or any(
            e["tool"] == tool and all(args.get(k) == v for k, v in e.get("args", {}).items())
            for e in expected)
    return approve
