```sh
source venv/bin/activate
pip install uv
uv init
uv add filelock pydantic-settings dataclasses typer

uv sync
uv sync --active

uv run main.py
```