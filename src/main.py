"""Точка входа PAWS: собирает приложение и запускает веб-сервер."""

import uvicorn

from src.app_factory import create_app

app = create_app()


def main() -> None:
    """Запускает веб-сервер через uv run paws."""
    uvicorn.run("src.main:app", host="127.0.0.1", port=8000, reload=True)


if __name__ == "__main__":
    main()
