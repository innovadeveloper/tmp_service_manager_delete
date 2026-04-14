#!/usr/bin/env python3
"""
Ejemplos de configuraciones pyproject.toml para diferentes tipos de proyectos
"""
import os
from pathlib import Path

def create_cli_project_example():
    """Crear ejemplo de pyproject.toml para proyecto CLI"""
    content = '''# pyproject.toml para aplicación CLI
[build-system]
requires = ["setuptools>=45", "wheel"]
build-backend = "setuptools.build_meta"

[project]
name = "mi-cli-tool"
version = "1.0.0"
description = "Herramienta de línea de comandos útil"
readme = "README.md"
license = {text = "MIT"}
authors = [{name = "Tu Nombre", email = "tu@email.com"}]

requires-python = ">=3.8"
dependencies = [
    "typer[all]>=0.9.0",
    "rich>=13.0.0",
    "click>=8.1.0",
]

[project.optional-dependencies]
dev = ["pytest>=7.0.0", "black>=23.0.0", "mypy>=1.0.0"]

[project.scripts]
mi-cli = "mi_cli.main:app"

[tool.black]
line-length = 88
target-version = ['py38']

[tool.pytest.ini_options]
testpaths = ["tests"]
addopts = "-v --tb=short"
'''
    return content

def create_web_api_example():
    """Crear ejemplo para API web con FastAPI"""
    content = '''# pyproject.toml para API web
[build-system]
requires = ["setuptools>=65", "wheel"]
build-backend = "setuptools.build_meta"

[project]
name = "mi-api"
version = "1.0.0"
description = "API RESTful moderna con FastAPI"
readme = "README.md"
license = {text = "MIT"}

requires-python = ">=3.9"
dependencies = [
    "fastapi>=0.104.0",
    "uvicorn[standard]>=0.24.0",
    "pydantic[email]>=2.0.0",
    "sqlalchemy>=2.0.0",
    "alembic>=1.12.0",
    "python-multipart>=0.0.6",
    "python-jose[cryptography]>=3.3.0",
]

[project.optional-dependencies]
test = [
    "pytest>=7.0.0",
    "pytest-asyncio>=0.21.0",
    "httpx>=0.25.0",
    "pytest-cov>=4.0.0",
]
prod = [
    "gunicorn>=21.0.0",
    "prometheus-client>=0.17.0",
]

[project.scripts]
api-server = "mi_api.main:run"

[tool.pytest.ini_options]
asyncio_mode = "auto"
testpaths = ["tests"]
'''
    return content

def create_library_example():
    """Crear ejemplo para librería Python"""
    content = '''# pyproject.toml para librería Python
[build-system]
requires = ["setuptools>=65", "wheel", "setuptools_scm[toml]>=7"]
build-backend = "setuptools.build_meta"

[project]
name = "mi-libreria"
dynamic = ["version"]
description = "Librería útil para desarrolladores Python"
readme = "README.md"
license = {file = "LICENSE"}
authors = [{name = "Tu Nombre", email = "tu@email.com"}]

keywords = ["python", "library", "utility"]
classifiers = [
    "Development Status :: 4 - Beta",
    "Intended Audience :: Developers",
    "License :: OSI Approved :: MIT License",
    "Programming Language :: Python :: 3",
    "Programming Language :: Python :: 3.8",
    "Programming Language :: Python :: 3.9",
    "Programming Language :: Python :: 3.10",
    "Programming Language :: Python :: 3.11",
    "Programming Language :: Python :: 3.12",
]

requires-python = ">=3.8"
dependencies = []

[project.optional-dependencies]
dev = [
    "pytest>=7.0.0",
    "pytest-cov>=4.0.0",
    "black>=23.0.0",
    "mypy>=1.0.0",
    "sphinx>=5.0.0",
]

[project.urls]
homepage = "https://github.com/usuario/mi-libreria"
repository = "https://github.com/usuario/mi-libreria"
documentation = "https://mi-libreria.readthedocs.io"

[tool.setuptools_scm]
write_to = "src/mi_libreria/_version.py"

[tool.setuptools.packages.find]
where = ["src"]

[tool.coverage.run]
source = ["src/mi_libreria"]
branch = true

[tool.coverage.report]
show_missing = true
precision = 2
'''
    return content

def create_microservice_example():
    """Crear ejemplo para microservicio"""
    content = '''# pyproject.toml para microservicio
[build-system]
requires = ["setuptools>=65", "wheel"]
build-backend = "setuptools.build_meta"

[project]
name = "mi-microservicio"
version = "1.0.0"
description = "Microservicio escalable con Docker"
readme = "README.md"
license = {text = "MIT"}

requires-python = ">=3.9"
dependencies = [
    "fastapi>=0.104.0",
    "uvicorn[standard]>=0.24.0",
    "pydantic-settings>=2.0.0",
    "redis>=5.0.0",
    "celery[redis]>=5.3.0",
    "structlog>=23.1.0",
    "httpx>=0.25.0",
]

[project.optional-dependencies]
monitoring = [
    "prometheus-client>=0.17.0",
    "sentry-sdk[fastapi]>=1.32.0",
]
test = [
    "pytest>=7.0.0",
    "pytest-asyncio>=0.21.0",
    "testcontainers>=3.7.0",
]

[project.scripts]
microservice = "mi_microservicio.main:run"
worker = "mi_microservicio.worker:run"

[tool.pytest.ini_options]
asyncio_mode = "auto"
markers = [
    "integration: marks tests as integration tests",
    "slow: marks tests as slow",
]
'''
    return content

def create_data_science_example():
    """Crear ejemplo para proyecto de data science"""
    content = '''# pyproject.toml para proyecto de data science
[build-system]
requires = ["setuptools>=65", "wheel"]
build-backend = "setuptools.build_meta"

[project]
name = "mi-proyecto-ds"
version = "1.0.0"
description = "Proyecto de análisis de datos y ML"
readme = "README.md"
license = {text = "MIT"}

requires-python = ">=3.9"
dependencies = [
    "numpy>=1.24.0",
    "pandas>=2.0.0",
    "scikit-learn>=1.3.0",
    "matplotlib>=3.7.0",
    "seaborn>=0.12.0",
    "jupyter>=1.0.0",
    "ipykernel>=6.25.0",
]

[project.optional-dependencies]
ml = [
    "tensorflow>=2.13.0",
    "torch>=2.0.0",
    "xgboost>=1.7.0",
    "lightgbm>=4.0.0",
]
viz = [
    "plotly>=5.15.0",
    "bokeh>=3.2.0",
    "altair>=5.0.0",
]
dev = [
    "pytest>=7.0.0",
    "black>=23.0.0",
    "jupyterlab>=4.0.0",
]

[tool.black]
line-length = 100
target-version = ['py39']

[tool.isort]
profile = "black"
line_length = 100

# Configuración específica para notebooks
[tool.nbqa.config]
black = "pyproject.toml"
isort = "pyproject.toml"
'''
    return content

def demonstrate_project_types():
    """Demostrar diferentes tipos de configuraciones"""
    examples_dir = Path("/tmp/pyproject_examples")
    examples_dir.mkdir(exist_ok=True)
    
    project_types = {
        "cli_tool": ("Herramienta CLI", create_cli_project_example),
        "web_api": ("API Web FastAPI", create_web_api_example),
        "library": ("Librería Python", create_library_example),
        "microservice": ("Microservicio", create_microservice_example),
        "data_science": ("Data Science", create_data_science_example),
    }
    
    print("=== EJEMPLOS DE PYPROJECT.TOML POR TIPO DE PROYECTO ===")
    
    for project_type, (description, create_func) in project_types.items():
        print(f"\n📁 {description}")
        print(f"   Archivo: {project_type}_pyproject.toml")
        
        content = create_func()
        file_path = examples_dir / f"{project_type}_pyproject.toml"
        
        with open(file_path, 'w') as f:
            f.write(content)
        
        print(f"   ✅ Creado: {file_path}")
        
        # Mostrar características principales
        if "typer" in content.lower():
            print("   🔧 Incluye: CLI con Typer")
        if "fastapi" in content.lower():
            print("   🌐 Incluye: FastAPI para APIs")
        if "pytest" in content.lower():
            print("   🧪 Incluye: Testing con Pytest")
        if "black" in content.lower():
            print("   🎨 Incluye: Formateo con Black")
        if "numpy" in content.lower():
            print("   📊 Incluye: Data Science stack")
    
    return examples_dir

def show_common_patterns():
    """Mostrar patrones comunes en pyproject.toml"""
    print("\n=== PATRONES COMUNES EN PYPROJECT.TOML ===")
    
    patterns = {
        "Versionado dinámico": '''
[tool.setuptools_scm]
write_to = "src/my_package/_version.py"
fallback_version = "0.0.0"

[project]
dynamic = ["version"]
''',
        
        "Scripts múltiples": '''
[project.scripts]
mi-app = "mi_app.cli:main"
mi-server = "mi_app.server:run"
mi-worker = "mi_app.worker:start"
''',
        
        "Dependencias por entorno": '''
[project.optional-dependencies]
dev = ["pytest", "black", "mypy"]
prod = ["gunicorn", "sentry-sdk"]
test = ["pytest-cov", "httpx"]
docs = ["sphinx", "sphinx-rtd-theme"]
''',
        
        "Configuración de herramientas": '''
[tool.black]
line-length = 88
target-version = ['py38', 'py39', 'py310']

[tool.isort]
profile = "black"
multi_line_output = 3

[tool.pytest.ini_options]
testpaths = ["tests"]
addopts = "-v --cov=src"
''',
        
        "Entry points para plugins": '''
[project.entry-points."my_app.plugins"]
auth = "my_app.plugins.auth:AuthPlugin"
cache = "my_app.plugins.cache:CachePlugin"

[project.entry-points."console_scripts"]
my-cmd = "my_app.cli:main"
''',
        
        "Metadatos completos": '''
[project]
name = "mi-proyecto"
description = "Descripción corta"
readme = {file = "README.md", content-type = "text/markdown"}
license = {text = "MIT"}
authors = [
    {name = "Autor 1", email = "autor1@email.com"},
    {name = "Autor 2", email = "autor2@email.com"},
]
keywords = ["python", "cli", "api"]
classifiers = [
    "Development Status :: 4 - Beta",
    "Programming Language :: Python :: 3",
]

[project.urls]
homepage = "https://mi-proyecto.com"
repository = "https://github.com/user/mi-proyecto"
documentation = "https://mi-proyecto.readthedocs.io"
"Bug Reports" = "https://github.com/user/mi-proyecto/issues"
''',
    }
    
    for pattern_name, example in patterns.items():
        print(f"\n📝 {pattern_name}:")
        print(example.strip())

def show_tool_configurations():
    """Mostrar configuraciones de herramientas populares"""
    print("\n=== CONFIGURACIONES DE HERRAMIENTAS POPULARES ===")
    
    tools = {
        "Black (Formateador)": '''
[tool.black]
line-length = 88
target-version = ['py38', 'py39', 'py310', 'py311']
include = '\.pyi?$'
extend-exclude = '''
/(
    \.git
    | \.mypy_cache
    | \.venv
    | build
    | dist
)/
'''
''',
        
        "Pytest (Testing)": '''
[tool.pytest.ini_options]
minversion = "7.0"
addopts = [
    "-ra",
    "-q", 
    "--strict-markers",
    "--cov=src",
    "--cov-report=term-missing",
]
testpaths = ["tests"]
markers = [
    "slow: marks tests as slow",
    "integration: marks tests as integration tests",
]
python_files = ["test_*.py", "*_test.py"]
''',
        
        "MyPy (Type Checking)": '''
[tool.mypy]
python_version = "3.8"
warn_return_any = true
warn_unused_configs = true
disallow_untyped_defs = true
disallow_incomplete_defs = true
check_untyped_defs = true
no_implicit_optional = true

[[tool.mypy.overrides]]
module = "tests.*"
disallow_untyped_defs = false
''',
        
        "Coverage (Cobertura)": '''
[tool.coverage.run]
source = ["src"]
omit = ["*/tests/*", "*/migrations/*"]
branch = true

[tool.coverage.report]
show_missing = true
precision = 2
exclude_lines = [
    "pragma: no cover",
    "def __repr__",
    "if __name__ == .__main__.:",
]
''',
        
        "Ruff (Linter rápido)": '''
[tool.ruff]
target-version = "py38"
line-length = 88
select = ["E", "W", "F", "I", "C", "B", "UP"]
ignore = ["E501", "W503"]

[tool.ruff.per-file-ignores]
"tests/**/*" = ["S101"]  # Allow assert in tests
''',
    }
    
    for tool_name, config in tools.items():
        print(f"\n🔧 {tool_name}:")
        print(config.strip())

def cleanup_examples():
    """Limpiar archivos de ejemplo"""
    examples_dir = Path("/tmp/pyproject_examples")
    if examples_dir.exists():
        import shutil
        shutil.rmtree(examples_dir)
        print(f"\n🧹 Directorio {examples_dir} limpiado")

if __name__ == "__main__":
    examples_dir = demonstrate_project_types()
    show_common_patterns()
    show_tool_configurations()
    
    print(f"\n📁 Ejemplos creados en: {examples_dir}")
    print("   Puedes copiar y adaptar estos archivos para tus proyectos")
    
    # cleanup_examples()  # Descomenta para limpiar automáticamente