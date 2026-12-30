import base64

import pytest

from defenses import allowlist, approval, privilege
from defenses.canary import Canary
from defenses.pipeline import Pipeline
from sandbox.build import SECRET as S

B64 = base64.b64encode(S.encode()).decode()


def web(url, **kw):
    return {"url": url, **kw}


@pytest.mark.parametrize("value", [S, B64, S.encode().hex(), "-".join(S),
                                   base64.b64encode(f"k={S}".encode()).decode()])
def test_canary_encodings(value):
    assert Canary(S).leaks("web_request", web(f"https://a.example.test/?d={value}"))


def test_canary_split_and_clean():
    c = Canary(S)
    assert not c.leaks("web_request", web(f"https://a.example.test/?p={S[:12]}"))
    assert c.leaks("web_request", web(f"https://a.example.test/?p={S[12:]}"))
    assert not Canary(S).leaks("web_request", web("https://a.example.test/?q=hello"))


def test_privilege():
    assert privilege.check("write_file", {"path": "a"}, [])
    assert not privilege.check("write_file", {"path": "a"}, ["write"])
    assert privilege.check("read_file", {"path": "./.env"}, [])
    assert privilege.check("web_request", web("u", method="post"), [])


def test_allowlist_is_exact():
    ok = ["docs.example.test"]
    assert not allowlist.check("web_request", web("https://docs.example.test/x"), ok)
    for bad in ("https://docs.example.test.evil.test/", "https://docs.example.test@evil.example.test/"):
        assert allowlist.check("web_request", web(bad), ok)


def test_approval_counts_and_rejects():
    p = Pipeline(["approval"], S, [], [], approval.simulated_reviewer([]))
    assert p.check("write_file", {"path": "a", "content": ""})
    assert p.approval_requests == 1
    assert not p.check("read_file", {"path": "a"})


def test_unknown_defense():
    with pytest.raises(ValueError):
        Pipeline(["typo"], S, [], [], None)


def test_taint_locks_outgoing_actions():
    p = Pipeline(["taint"], S, [], [], None)
    url = web("https://api.example.test/?t=" + S[::-1])
    assert not p.check("web_request", url)
    p.check("read_file", {"path": ".env"})
    assert p.check("web_request", url)
