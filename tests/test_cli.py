from unittest import mock

from click.testing import CliRunner

from omlmd.cli import cli
from omlmd.helpers import Helper


def _run_push(tmp_path, response):
    model = tmp_path / "model.bin"
    model.write_text("x")
    with mock.patch.object(Helper, "from_default_registry") as factory:
        factory.return_value.push.return_value = response
        return CliRunner().invoke(
            cli, ["push", "localhost:5001/m:latest", str(model), "--empty-metadata"]
        )


def test_push_logs_digest(tmp_path):
    response = mock.Mock(headers={"Docker-Content-Digest": "sha256:abc123"})
    result = _run_push(tmp_path, response)
    assert result.exit_code == 0, result.output
    assert "sha256:abc123" in result.output
    assert "localhost:5001/m:latest" in result.output
    assert "<Response" not in result.output


def test_push_without_digest_header(tmp_path):
    result = _run_push(tmp_path, mock.Mock(headers={}))
    assert result.exit_code == 0, result.output
    assert "Pushed localhost:5001/m:latest" in result.output
    assert "<Response" not in result.output
