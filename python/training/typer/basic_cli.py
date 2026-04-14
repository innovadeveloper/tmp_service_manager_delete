#!/usr/bin/env python3
"""
Typer - Ejemplos básicos de CLI con decoradores
"""
import typer
from typing import Optional
from enum import Enum

app = typer.Typer()

class LogLevel(str, Enum):
    debug = "debug"
    info = "info"
    warning = "warning"
    error = "error"

# % python basic_cli.py hello kenny --age 33
# Hola kenny! Tienes 33 años.
@app.command()
def hello(
    name: str = typer.Argument(..., help="Nombre de la persona"),
    age: Optional[int] = typer.Option(None, "--age", "-a", help="Edad de la persona"),
    verbose: bool = typer.Option(False, "--verbose", "-v", help="Modo verbose"),
):
    """
    Comando básico que saluda a una persona
    """
    if verbose:
        typer.echo(f"Ejecutando comando con verbose activado...")
    
    greeting = f"Hola {name}!"
    if age:
        greeting += f" Tienes {age} años."
    
    typer.echo(greeting)

#  % python basic_cli.py config --help
# ╭─ Options ────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────╮
# │ --sample               -s        TEXT                        Sample value [default: sample]                                                                                                              │
# │ --sample-organization  -s-o      TEXT                        Sample value [default: sample_organization]                                                                                                 │
# │ --host                 -h        TEXT                        Host del servidor [default: localhost]                                                                                                      │
# │ --port                 -p        INTEGER                     Puerto del servidor [default: 8080]                                                                                                         │
# │ --log-level                      [debug|info|warning|error]  Nivel de log [default: info]                                                                                                                │
# │ --debug                                                      Activar modo debug                                                                                                                          │
# │ --help                                                       Show this message and exit.                                                                                                                 │
# ╰──────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────╯

# python basic_cli.py config -h 192.168.1.1 --port 3000 --log-level debug -s data -s-o e2
@app.command()
def config(
    sample: str = typer.Option("sample", "--sample", "-s", help="Sample value"),
    sample_organization: str = typer.Option("sample_organization", "--sample-organization", "-s-o", help="Sample value"),
    host: str = typer.Option("localhost", "--host", "-h", help="Host del servidor"),
    port: int = typer.Option(8080, "--port", "-p", help="Puerto del servidor"),
    log_level: LogLevel = typer.Option(LogLevel.info, "--log-level", help="Nivel de log"),
    debug: bool = typer.Option(False, "--debug", help="Activar modo debug"),
):
    """
    Configurar parámetros del servidor
    """
    typer.echo(f"Configuración:")
    typer.echo(f"  Sample-Organization: {sample_organization}")
    typer.echo(f"  Sample: {sample}")
    typer.echo(f"  Host: {host}")
    typer.echo(f"  Puerto: {port}")
    typer.echo(f"  Log Level: {log_level.value}")
    typer.echo(f"  Debug: {debug}")

# % python basic_cli.py process-files ./basic_cli.py --output ./output.tmp
@app.command()
def process_files(
    input_dir: typer.FileText = typer.Argument(..., help="Archivo de entrada"),
    output_file: typer.FileTextWrite = typer.Option(None, "--output", "-o", help="Archivo de salida"),
):
    """
    Procesar archivos de entrada y salida
    """
    content = input_dir.read()
    typer.echo(f"Procesando {len(content)} caracteres...")
    
    if output_file:
        output_file.write(f"Procesado: {content}")
        typer.echo(f"Resultado guardado en {output_file.name}")
    else:
        typer.echo("Sin archivo de salida especificado")

if __name__ == "__main__":
    app()