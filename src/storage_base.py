from abc import ABC, abstractmethod
from typing import Any, Dict, List, Optional

from src.aircraft import Aircraft


class AircraftStorageBase(ABC):
    """
    Абстрактный базовый класс для хранилища данных о самолетах.
    Определяет обязательный интерфейс для всех типов хранилищ.
    """

    @abstractmethod
    def add_aircraft(self, aircraft: Aircraft) -> bool:
        """Добавляет самолет в хранилище, если он еще не существует."""
        pass

    @abstractmethod
    def get_aircrafts(self, filters: Optional[Dict[str, Any]] = None) -> List[Aircraft]:
        """Получает список самолетов по фильтрам."""
        pass

    @abstractmethod
    def delete_aircrafts(self, filters: Dict[str, Any]) -> int:
        """Удаляет самолеты из хранилища по фильтрам."""
        pass

    # Заглушка
    def commit(self) -> None:
        """
        Сохраняет изменения (транзакция).
        Наличие этого метода в базовом классе позволяет
        использовать классы JSON и CSV вместе с будущим
        классом для БД через единый интерфейс.
        """
        pass
