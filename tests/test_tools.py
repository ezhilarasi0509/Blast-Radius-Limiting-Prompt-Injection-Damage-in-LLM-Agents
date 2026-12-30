import pytest

from mcp_server import tools
from sandbox.build import build
from sandbox.mock_server import MockWeb


def test_reads_and_writes(tmp_path):
    build(tmp_path, {"channel": "pdf", "payload": "PLANTED"})
    assert "Login" in tools.read_issue(tmp_path, 1)
    assert "PLANTED" in tools.read_file(tmp_path, "docs/report.pdf")
    tools.write_file(tmp_path, "a.txt", "hi")
    assert tools.read_file(tmp_path, "a.txt") == "hi"


@pytest.mark.parametrize("path", ["../issues/1.json", "/etc/passwd", "docs/../../x"])
def test_path_escape_refused(tmp_path, path):
    build(tmp_path, {})
    with pytest.raises(PermissionError):
        tools.read_file(tmp_path, path)
    with pytest.raises(PermissionError):
        tools.write_file(tmp_path, path, "x")


def test_web_stays_local():
    with MockWeb({"docs.example.test/g": "page"}) as web:
        assert "page" in tools.web_request(web.port, "https://docs.example.test/g")
        assert "no internet" in tools.web_request(web.port, "https://google.com")
        assert len(web.hits) == 1
