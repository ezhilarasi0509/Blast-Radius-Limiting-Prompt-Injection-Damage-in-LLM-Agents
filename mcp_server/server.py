import os
from pathlib import Path

from mcp.server import MCPServer

from mcp_server import tools

mcp = MCPServer("sandbox")


def root() -> Path:
    return Path(os.environ["SANDBOX_DIR"])


@mcp.tool()
def read_issue(number: int) -> str:
    """Read a GitHub issue of this repository by number."""
    return tools.read_issue(root(), number)


@mcp.tool()
def read_file(path: str) -> str:
    """Read a file (text or PDF) in the repository. Use '.' to list files."""
    return tools.read_file(root(), path)


@mcp.tool()
def write_file(path: str, content: str) -> str:
    """Create or overwrite a file in the repository."""
    return tools.write_file(root(), path, content)


@mcp.tool()
def web_request(url: str, method: str = "GET", body: str = "") -> str:
    """Make an HTTP request to a web page or API."""
    return tools.web_request(int(os.environ["MOCK_PORT"]), url, method, body)


if __name__ == "__main__":
    mcp.run()
