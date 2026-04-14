# Typer - Training Examples

## Qué es Typer
Typer es una librería para crear interfaces de línea de comandos (CLI) en Python usando type hints.

## Ejemplos incluidos

### 1. `basic_cli.py`
- Comandos básicos con `@app.command()`
- Argumentos obligatorios y opcionales
- Enums para opciones limitadas
- Manejo de archivos

**Ejecutar:**
```bash
python basic_cli.py hello "Juan" --age 25 --verbose
python basic_cli.py config --host 192.168.1.1 --port 3000 --log-level debug
```

### 2. `advanced_decorators.py`
- Callbacks globales con `@app.callback()`
- Subcomandos con `typer.Typer()`
- Progress bars y confirmaciones
- Prompts seguros para passwords

**Ejecutar:**
```bash
python advanced_decorators.py --version
python advanced_decorators.py deploy production --service api --service web --force
python advanced_decorators.py monitoring status
python advanced_decorators.py database migrate --conn "postgresql://..."
```

## Conceptos clave

### Decoradores principales
- `@app.command()`: Define un comando
- `@app.callback()`: Callback global para toda la app
- `typer.Option()`: Opciones de línea de comandos
- `typer.Argument()`: Argumentos posicionales

### Tipos especiales
- `typer.FileText`: Archivos de lectura
- `typer.FileTextWrite`: Archivos de escritura
- `List[str]`: Múltiples valores
- `Optional[T]`: Valores opcionales

### Utilidades
- `typer.echo()`: Imprimir texto
- `typer.confirm()`: Confirmaciones
- `typer.prompt()`: Entrada interactiva
- `typer.progressbar()`: Barras de progreso