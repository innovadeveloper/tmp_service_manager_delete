#!/usr/bin/env python3
"""
Typer - Decoradores avanzados y callbacks
"""
import typer
from typing import Optional, List
import time

app = typer.Typer()

# Estado global para demostrar callbacks
app_state = {}

def version_callback(value: bool):
    """Callback para mostrar versión"""
    if value:
        typer.echo("Mi App v1.0.0")
        raise typer.Exit()

@app.callback()
def main(
    verbose: bool = typer.Option(False, "--verbose", "-v", help="Modo verbose"),
    version: Optional[bool] = typer.Option(None, "--version", callback=version_callback, help="Mostrar versión"),
):
    """
    CLI principal con callback global
    """
    app_state["verbose"] = verbose
    if verbose:
        typer.echo("Modo verbose activado globalmente")

# python advanced_decorators.py -v deploy production --service api --service web --force
# python advanced_decorators.py deploy production --service api --service web --force
@app.command()
def deploy(
    env: str = typer.Argument(..., help="Entorno de despliegue"),
    services: List[str] = typer.Option([], "--service", "-s", help="Servicios específicos"),
    force: bool = typer.Option(False, "--force", "-f", help="Forzar despliegue"),
    dry_run: bool = typer.Option(False, "--dry-run", help="Simular sin ejecutar"),
):
    """
    Comando de despliegue con múltiples opciones
    """
    if app_state.get("verbose"):
        typer.echo("Ejecutando en modo verbose...")
    
    typer.echo(f"Desplegando en entorno: {env}")
    
    if services:
        typer.echo(f"Servicios específicos: {', '.join(services)}")
    else:
        typer.echo("Desplegando todos los servicios")
    
    if dry_run:
        typer.echo("🔍 MODO DRY-RUN - No se ejecutarán cambios reales")
        return
    
    if force:
        typer.echo("⚠️  Despliegue forzado - sin confirmaciones")
    else:
        confirm = typer.confirm("¿Continuar con el despliegue?")
        if not confirm:
            typer.echo("Despliegue cancelado")
            raise typer.Abort()
    
    with typer.progressbar(range(5), label="Desplegando") as progress:
        for _ in progress:
            time.sleep(0.5)
    
    typer.echo("✅ Despliegue completado")

@app.command()
def database(
    action: str = typer.Argument(..., help="Acción: migrate, backup, restore"),
    connection_string: Optional[str] = typer.Option(None, "--conn", help="String de conexión"),
):
    """
    Gestión de base de datos
    """
    if action not in ["migrate", "backup", "restore"]:
        typer.echo("❌ Acción no válida. Use: migrate, backup, restore")
        raise typer.Exit(1)
    
    if not connection_string:
        connection_string = typer.prompt("String de conexión")
    
    password = typer.prompt("Password..", hide_input=True)
    
    typer.echo(f"Ejecutando {action} en base de datos...")
    typer.echo(f"Conexión: {connection_string}")
    typer.echo("Password: ***")

# # Subcomandos con grupos
# monitoring = typer.Typer()
# app.add_typer(monitoring, name="monitoring", help="Comandos de monitoreo")

# @monitoring.command("status")
# def monitoring_status():
#     """Estado del sistema de monitoreo"""
#     typer.echo("📊 Estado del monitoreo: Activo")

# @monitoring.command("logs")
# def monitoring_logs(
#     service: str = typer.Argument(..., help="Nombre del servicio"),
#     lines: int = typer.Option(100, "--lines", "-n", help="Número de líneas"),
#     follow: bool = typer.Option(False, "--follow", "-f", help="Seguir logs en tiempo real"),
# ):
#     """Ver logs de servicios"""
#     typer.echo(f"📋 Mostrando {lines} líneas de logs para {service}")
#     if follow:
#         typer.echo("Siguiendo logs en tiempo real... (Ctrl+C para salir)")

if __name__ == "__main__":
    app()