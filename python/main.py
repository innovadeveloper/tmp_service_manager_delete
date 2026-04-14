"""
Entrypoint CLI — reemplaza main.sh.

Uso:
  janus-manager start <company> <unit> <cam>
  janus-manager stop <mpid>
  janus-manager list
"""
import sys

import typer

from db import init_db
from streams import list_streams, start_stream, stop_stream

app = typer.Typer(add_completion=False, help="Gestor de mountpoints Janus via RTP")


@app.callback(invoke_without_command=True)
def _bootstrap(ctx: typer.Context) -> None:
    init_db()
    if ctx.invoked_subcommand is None:
        typer.echo(ctx.get_help())


@app.command()
def start(
    company: str = typer.Argument(..., help="Empresa"),
    unit: str = typer.Argument(..., help="Unidad"),
    cam: str = typer.Argument(..., help="Cámara"),
) -> None:
    """Crea o reutiliza un stream RTP en Janus y publica los puertos en Redis."""
    result = start_stream(company, unit, cam)

    if result.reused:
        typer.echo("\nStream reutilizado")
    else:
        typer.echo("\nStream creado")

    typer.echo(f"Stream ID   : {result.mpid}")
    typer.echo(f"Video port  : {result.v_rtp}")
    typer.echo(f"Audio port  : {result.a_rtp}")

    if not result.reused:
        typer.echo("\nEnvía RTP a esos puertos desde tu encoder")
        typer.echo(f"Para borrar : janus-manager stop {result.mpid}")


@app.command()
def stop(
    mpid: int = typer.Argument(..., help="ID del mountpoint a eliminar"),
) -> None:
    """Destruye un stream activo en Janus y libera sus puertos."""
    try:
        stop_stream(mpid)
        typer.echo(f"Stream {mpid} eliminado")
    except ValueError as exc:
        typer.echo(str(exc), err=True)
        raise typer.Exit(1)


@app.command(name="list")
def list_cmd() -> None:
    """Muestra todos los streams activos."""
    streams = list_streams()
    if not streams:
        typer.echo("No hay streams activos")
        return

    typer.echo(f"{'ID':<12} {'V_RTP':<8} {'A_RTP':<8} {'COMPANY':<16} {'UNIT':<12} CAM")
    typer.echo("-" * 64)
    for s in streams:
        typer.echo(
            f"{s['mpid']:<12} {s['v_rtp']:<8} {s['a_rtp']:<8} "
            f"{s['company']:<16} {s['unit']:<12} {s['cam']}"
        )


if __name__ == "__main__":
    app()
