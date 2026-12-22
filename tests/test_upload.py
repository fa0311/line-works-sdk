import io
from types import SimpleNamespace
from typing import Any
from unittest.mock import MagicMock

import pytest
from PIL import Image

from line_works.client import ChannelType, LineWorks
from line_works.exceptions import UploadException

NAME = "%E7%94%BB%E5%83%8F%201.png"


def upload(monkeypatch: pytest.MonkeyPatch, body: dict[str, Any]) -> Any:
    issue = MagicMock(return_value=SimpleNamespace(var_resource_path="/r"))
    monkeypatch.setattr(LineWorks, "model_post_init", lambda *_: None)
    monkeypatch.setattr(LineWorks, "issue_resource_path", issue)
    session = MagicMock()
    session.post.return_value.json.return_value = body
    works = LineWorks.model_construct(contact_no=1, session=session)
    image = io.BytesIO()
    Image.new("RGB", (4, 3)).save(image, "PNG")
    works.send_image_message_with_file(
        1, ChannelType.EXTERNAL_LINE_GROUP, image.getvalue(), "画像 1.png"
    )
    request = issue.call_args.kwargs["issue_resource_path_request"]
    assert request.filename == NAME
    return session.post


def test_upload_encodes_file_name(monkeypatch: pytest.MonkeyPatch) -> None:
    result = {
        "accessKey": "a",
        "resourceCid": "c",
        "resourceSize": 1,
        "InjectionUploaded": "false",
        "streamLength": 1,
    }
    post = upload(
        monkeypatch, {"code": 0, "message": "success", "result": result}
    )
    assert NAME in post.call_args.kwargs["headers"]["x-extras"]
    assert post.call_args.kwargs["files"]["file"][0] == NAME


def test_upload_refused(monkeypatch: pytest.MonkeyPatch) -> None:
    with pytest.raises(UploadException):
        upload(monkeypatch, {"code": 3100, "message": "blocked"})
