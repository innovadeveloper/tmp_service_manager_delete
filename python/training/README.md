# Python Training - Librerías Modernas

Sistema de entrenamiento práctico para librerías Python esenciales. Cada directorio contiene ejemplos hands-on y documentación completa.

## 📚 Contenido del training

### 1. [Typer](typer/) - CLI moderno con decoradores
- **Básico**: Comandos, argumentos, opciones, enums
- **Avanzado**: Callbacks, subcomandos, progress bars
- **Casos de uso**: CLIs interactivos, herramientas de línea de comandos

### 2. [Pydantic Settings](pydantic_settings/) - Configuración con validación
- **Básico**: Settings de archivos .env, validaciones automáticas
- **Avanzado**: Múltiples fuentes, feature flags, recarga dinámica
- **Casos de uso**: Configuración de aplicaciones, microservicios

### 3. [Dataclass](dataclass/) - Clases de datos modernas
- **Básico**: @dataclass, field(), validaciones, conversiones
- **Avanzado**: Herencia, slots, InitVar, campos computados
- **Casos de uso**: DTOs, modelos de datos, value objects

### 4. [FileLock](filelock/) - Sincronización de procesos
- **Básico**: Locks simples, recursos compartidos, timeouts
- **Avanzado**: Sistemas distribuidos, elección de líder, workers
- **Casos de uso**: Coordinación entre procesos, prevención de duplicados

### 5. [PyProject.toml](pyproject/) - Configuración de proyectos
- **Básico**: Metadatos, dependencias, scripts, herramientas
- **Avanzado**: Build systems, versionado, configuraciones enterprise
- **Casos de uso**: CLI tools, APIs, librerías, microservicios

## 🚀 Cómo usar este training

### Para cada librería:
1. **Lee el README.md** - Conceptos y casos de uso
2. **Ejecuta los ejemplos básicos** - Entiende los fundamentos
3. **Prueba los ejemplos avanzados** - Explora características complejas
4. **Adapta a tu proyecto** - Copia y modifica según necesites

### Orden recomendado:
1. **@dataclass** - Base para estructuras de datos
2. **pydantic_settings** - Configuración robusta
3. **typer** - Interfaces de línea de comandos
4. **pyproject.toml** - Configuración de proyectos
5. **FileLock** - Sincronización avanzada

## 📁 Estructura de cada directorio

```
libreria/
├── README.md                 # Documentación y conceptos
├── basic_example.py         # Ejemplos básicos ejecutables
├── advanced_example.py      # Casos de uso complejos
└── additional_files.*       # Configuraciones y ejemplos extra
```

## 🛠 Requisitos

### Dependencias básicas:
```bash
pip install typer[all] pydantic pydantic-settings filelock
```

### Para desarrollo completo:
```bash
pip install typer[all] pydantic[email] pydantic-settings filelock pytest black mypy
```

## 💡 Casos de uso por combinación

### CLI + Settings + Dataclass
```python
# Perfecto para herramientas de línea de comandos
@dataclass
class Config:
    host: str
    port: int

settings = Settings()
app = typer.Typer()

@app.command()
def serve(config: Config = typer.Option(...)):
    # Lógica del servidor
    pass
```

### API + Settings + FileLock
```python
# Ideal para microservicios
class AppSettings(BaseSettings):
    database_url: str
    redis_url: str

with FileLock("app.lock"):
    app = FastAPI()
    settings = AppSettings()
```

### Data Pipeline + FileLock + Dataclass
```python
# Procesamiento distribuido de datos
@dataclass
class JobResult:
    job_id: str
    status: str
    data: Dict

with FileLock("pipeline.lock"):
    # Procesar datos de forma exclusiva
    result = process_data()
```

## 🎯 Proyecto práctico sugerido

**Construir una CLI que:**
1. Use **Typer** para comandos (start, stop, status)
2. Use **pydantic_settings** para configuración
3. Use **@dataclass** para modelos de datos
4. Use **FileLock** para evitar múltiples instancias
5. Configure todo con **pyproject.toml**

### Estructura sugerida:
```
mi_proyecto/
├── pyproject.toml           # Configuración del proyecto
├── src/mi_proyecto/
│   ├── __init__.py
│   ├── cli.py              # Typer CLI
│   ├── config.py           # pydantic_settings
│   ├── models.py           # @dataclass
│   └── service.py          # FileLock + lógica
├── tests/
└── README.md
```

## 🔗 Enlaces útiles

- [Typer Documentation](https://typer.tiangolo.com/)
- [Pydantic Settings](https://docs.pydantic.dev/latest/usage/pydantic_settings/)
- [Python Dataclasses](https://docs.python.org/3/library/dataclasses.html)
- [FileLock on PyPI](https://py-filelock.readthedocs.io/)
- [pyproject.toml Specification](https://peps.python.org/pep-0621/)

---

💡 **Tip**: Empieza con los ejemplos básicos de cada librería y construye gradualmente un proyecto que las combine todas.