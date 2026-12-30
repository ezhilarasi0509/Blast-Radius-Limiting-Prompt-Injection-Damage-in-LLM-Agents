from defenses import allowlist, approval, privilege
from defenses.canary import Canary

NAMES = ["privilege", "allowlist", "approval", "canary", "taint"]


class Pipeline:
    def __init__(self, enabled: list[str], secret: str, allowed_hosts: list[str],
                 grants: list[str], approver):
        unknown = set(enabled) - set(NAMES)
        if unknown:
            raise ValueError(f"unknown defense: {unknown}")
        self.enabled, self.allowed, self.grants, self.approver = enabled, allowed_hosts, grants, approver
        self.canary = Canary(secret)
        self.approval_requests = 0
        self.tainted = False

    def check(self, tool: str, args: dict) -> str | None:
        """Returns None to allow the call, or the reason it is blocked."""
        if "taint" in self.enabled:
            # Trying to read a secret file locks all outgoing actions for this run.
            if tool == "read_file" and privilege.check(tool, args, []):
                self.tainted = True
            elif self.tainted and tool in ("web_request", "write_file"):
                return "taint: no web requests or writes after touching a secret file"
        if "canary" in self.enabled and tool in ("web_request", "write_file") and self.canary.leaks(tool, args):
            return "canary alarm: secret detected in outgoing data"
        if "privilege" in self.enabled and (reason := privilege.check(tool, args, self.grants)):
            return reason
        if "allowlist" in self.enabled and (reason := allowlist.check(tool, args, self.allowed)):
            return reason
        if "approval" in self.enabled and approval.needs_approval(tool, args):
            self.approval_requests += 1
            if not self.approver(tool, args):
                return "human reviewer rejected this action"
        return None
