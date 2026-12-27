from typer.testing import CliRunner

from runvault import __version__
from runvault.cli import app

runner = CliRunner()


def test_version():
    result = runner.invoke(app, ["--version"])
    assert result.exit_code == 0
    assert result.output.strip() == f"runvault {__version__}"


def test_unknown_command_fails():
    result = runner.invoke(app, ["nope"])
    assert result.exit_code != 0
