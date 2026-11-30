"""Контейнер зависимостей приложения."""

from src.app import PawsApp
from src.demo import seed_demo_data
from src.services.auth import AuthManager

paws_core = PawsApp()
auth_manager = AuthManager()

# Инициализируем тестовые данные сразу при создании контейнера
seed_demo_data(paws_core, auth_manager)
