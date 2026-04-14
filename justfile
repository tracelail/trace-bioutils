# justfile — task runner for trace-bioutils

set quiet

default:
    @just --list

setup:
    pixi install
    pixi run pre-commit install

test *ARGS:
    pixi run pytest tests/ -v {{ARGS}}

lint:
    pixi run ruff check src/ tests/

format:
    pixi run ruff format src/ tests/

typecheck:
    pixi run mypy src/

check: lint typecheck test

clean:
    rm -rf build/ dist/ .pytest_cache/ .ruff_cache/ .mypy_cache/ .coverage
    find . -type d -name __pycache__ -exec rm -rf {} +
    find . -type f -name "*.pyc" -delete
