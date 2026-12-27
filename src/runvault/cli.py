import typer

from runvault import __version__

app = typer.Typer(no_args_is_help=True)


def _print_version(value: bool):
    if value:
        typer.echo(f"runvault {__version__}")
        raise typer.Exit()


@app.callback()
def main(
    version: bool = typer.Option(
        False, "--version", callback=_print_version, is_eager=True, help="Show the version."
    ),
):
    """Flight recorder for HPC jobs."""
