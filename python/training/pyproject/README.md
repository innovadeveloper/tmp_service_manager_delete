# pyproject.toml - Training Examples

## Qué es pyproject.toml
Archivo estándar (PEP 518/517/621) para configurar proyectos Python modernos. Reemplaza setup.py, setup.cfg y otros archivos de configuración en un solo lugar.

## Ejemplos incluidos

### 1. `basic_pyproject.toml`
- Configuración básica completa
- Metadatos del proyecto (PEP 621)
- Dependencias principales y opcionales
- Scripts y entry points
- Configuración de herramientas básicas (Black, pytest, MyPy)

### 2. `advanced_pyproject.toml`
- Configuración para proyectos enterprise
- Múltiples herramientas de desarrollo
- Versionado automático con setuptools_scm
- Configuraciones avanzadas (Ruff, Pylint, Bandit)
- Pre-commit hooks
- Configuración para CI/CD

### 3. `project_examples.py`
- Ejemplos específicos por tipo de proyecto:
  - CLI tools con Typer
  - APIs web con FastAPI
  - Librerías Python
  - Microservicios
  - Proyectos de Data Science
- Patrones comunes
- Configuraciones de herramientas populares

**Ejecutar:**
```bash
python project_examples.py
```

## Estructura del archivo

### [build-system] (PEP 518)
```toml
[build-system]
requires = ["setuptools>=45", "wheel"]
build-backend = "setuptools.build_meta"
```

### [project] (PEP 621)
Metadatos del proyecto:
```toml
[project]
name = "mi-proyecto"
version = "1.0.0"
description = "Mi descripción"
authors = [{name = "Autor", email = "email@example.com"}]
dependencies = ["typer>=0.9.0"]
```

### Dependencias opcionales
```toml
[project.optional-dependencies]
dev = ["pytest", "black"]
test = ["pytest-cov"]
docs = ["sphinx"]
```

### Scripts
```toml
[project.scripts]
mi-cli = "mi_proyecto.cli:main"
```

### Configuración de herramientas
```toml
[tool.black]
line-length = 88

[tool.pytest.ini_options]
testpaths = ["tests"]
```

## Herramientas soportadas

### Formateo y linting
- **Black**: Formateador de código
- **isort**: Organizador de imports
- **Ruff**: Linter súper rápido
- **Flake8**: Linter tradicional
- **Pylint**: Análisis estático avanzado

### Testing
- **pytest**: Framework de testing
- **coverage**: Medición de cobertura
- **tox**: Testing en múltiples entornos

### Type checking
- **MyPy**: Verificador de tipos estático
- **Pydantic**: Validación de datos

### Seguridad
- **Bandit**: Análisis de vulnerabilidades
- **Safety**: Verificación de dependencias

### Build y packaging
- **setuptools**: Sistema de build estándar
- **setuptools_scm**: Versionado automático desde Git
- **wheel**: Formato de distribución

## Casos de uso por tipo de proyecto

### CLI Application
```toml
dependencies = ["typer[all]", "rich", "click"]

[project.scripts]
mi-cli = "mi_app.cli:app"
```

### Web API
```toml
dependencies = ["fastapi", "uvicorn[standard]", "pydantic"]

[project.optional-dependencies]
prod = ["gunicorn", "prometheus-client"]
```

### Library
```toml
[project]
dynamic = ["version"]

[tool.setuptools_scm]
write_to = "src/mi_lib/_version.py"
```

### Data Science
```toml
dependencies = [
    "numpy", "pandas", "scikit-learn",
    "matplotlib", "jupyter"
]
```

## Migración desde setup.py

### Antes (setup.py)
```python
from setuptools import setup

setup(
    name="mi-proyecto",
    version="1.0.0",
    install_requires=["typer"],
    entry_points={
        "console_scripts": ["cli=mi_proyecto.cli:main"]
    }
)
```

### Después (pyproject.toml)
```toml
[project]
name = "mi-proyecto"
version = "1.0.0"
dependencies = ["typer"]

[project.scripts]
cli = "mi_proyecto.cli:main"
```

## Mejores prácticas

1. **Usar version ranges**: `"typer>=0.9.0,<1.0.0"`
2. **Organizar dependencias**: Separar prod, dev, test
3. **Configurar herramientas**: Todo en un archivo
4. **Metadatos completos**: URLs, clasificadores, keywords
5. **Versionado automático**: Con setuptools_scm
6. **Entry points**: Para plugins y extensiones
7. **Pre-commit**: Configurar hooks de calidad