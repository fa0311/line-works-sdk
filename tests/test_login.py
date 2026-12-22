from pathlib import Path
from time import time
from unittest.mock import MagicMock

import pytest
from requests import Session

from line_works import config
from line_works.client import LineWorks


def test_login_cookies_do_not_expire(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    monkeypatch.setattr(config, "SESSION_DIR", str(tmp_path))
    monkeypatch.setattr(LineWorks, "model_post_init", lambda *_: None)
    session = Session()

    def post(*_: object, **__: object) -> MagicMock:
        session.cookies.set("NEO_SES", "x", expires=int(time()) + 86400)
        return MagicMock(json=lambda: {"accessUrl": "/"})

    monkeypatch.setattr(session, "get", MagicMock())
    monkeypatch.setattr(session, "post", post)
    works = LineWorks.model_construct(
        works_id="a", password="b", session=session
    )
    Path(works.session_dir).mkdir()
    works.login_with_id()
    assert [c.expires for c in session.cookies] == [None]
