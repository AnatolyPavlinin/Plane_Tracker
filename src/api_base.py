from abc import ABC, abstractmethod
from typing import Any, Dict, Optional, List
from src.aircraft import Aircraft


class APIAdapterBase(ABC):
    """
    Абстрактный класс для работы с API сервисов.
    """

    @abstractmethod
    def get_country_coordinates(self, country: str) -> Optional[Dict[str, Any]]:
        """
        Получает географические координаты страны.
        """
        pass

    @abstractmethod
    def get_aircrafts_in_area(self, lamin: str, lamax: str, lomin: str, lomax: str) -> Optional[Dict[str, Any]]:
        """
        Получает информацию о самолетах в заданной области.
        """
        pass

    @abstractmethod
    def get_aircrafts_by_country(self, country: str) -> Optional[List[Aircraft]]:
        """
        Получает информацию о самолетах в воздушном пространстве страны.
        """
        pass

    # Заглушка
    def close(self) -> None:
        """
        Закрывает соединение/сеанс с API.

        Для текущего адаптера на requests это не требуется,
        так как библиотека сама управляет соединениями.

        """
        pass
