import json
import os
from pathlib import Path
from typing import Any, Dict, List, Optional

from src.aircraft import Aircraft
from src.storage_base import AircraftStorageBase


class JSONAircraftStorage(AircraftStorageBase):
    """
    Класс для работы с данными о самолетах в формате JSON.
    """

    def __init__(self, filename: str = "data/aircrafts.json") -> None:
        """
        Инициализация хранилища.
        :param filename: Имя файла для хранения данных (по умолчанию 'data/aircrafts.json').
        """
        self.__filename = filename

        # Извлекаем путь к директории из полного пути к файлу
        file_path = Path(self.__filename)
        dir_path = file_path.parent

        # Создаем все необходимые папки, если их нет
        dir_path.mkdir(parents=True, exist_ok=True)

        self._initialize_file()

    def _initialize_file(self) -> None:
        """Создает пустой JSON-файл, если он не существует."""
        if not os.path.exists(self.__filename):
            with open(self.__filename, "w", encoding="utf-8") as f:
                json.dump([], f)

    def _load_data(self) -> List[Dict[str, Any]]:
        """Загружает данные из файла."""
        with open(self.__filename, "r", encoding="utf-8") as f:
            return json.load(f)

    def _save_data(self, data: List[Dict[str, Any]]) -> None:
        """Сохраняет данные в файл."""
        with open(self.__filename, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=4, ensure_ascii=False)

    def add_aircraft(self, aircraft: Aircraft) -> bool:
        """
        Добавляет самолет в файл.
        Проверяет наличие дубликатов по ICAO24 перед добавлением.
        """
        data = self._load_data()

        # Проверка на дубликат (уникальный идентификатор ICAO24)
        # Ищем по ключу из __slots__
        icao_exists = any(d.get("_icao24") == aircraft.icao24 for d in data)

        if not icao_exists:
            try:

                plane_dict = {
                    "_icao24": aircraft.icao24,
                    "_callsign": aircraft.callsign,
                    "_origin_country": aircraft.origin_country,
                    "_velocity": aircraft.velocity,
                    "_geo_altitude": aircraft.geo_altitude,
                }
                data.append(plane_dict)
                self._save_data(data)  # сохраняем данные в файл
                return True
            except Exception as e:
                # Если что-то пошло не так при сохранении (например, ошибка кодировки JSON)
                print(f"[DEBUG] Ошибка при сохранении в add_aircraft: {e}")
                return False

        return False  # Это случай, если дубликат уже был

    def get_aircrafts(self, filters: Optional[Dict[str, Any]] = None) -> List[Aircraft]:
        """Получает данные из файла с возможностью фильтрации."""
        data = self._load_data()

        if not filters:
            aircrafts_list = []
            for item in data:

                print(f"DEBUG: Чтение объекта из JSON: {item}")  # <-- Добавьте эту строку для отладки

                plane = Aircraft(
                    icao24=item.get("_icao24"),  # Ищем по имени из __slots__
                    callsign=item.get("_callsign"),
                    origin_country=item.get("_origin_country"),
                    velocity=item.get("_velocity", 0),
                    geo_altitude=item.get("_geo_altitude", 0),
                )
                aircrafts_list.append(plane)
            return aircrafts_list

        filtered_data = []
        for item in data:
            if all(str(item.get(key)) == str(value) for key, value in filters.items()):
                filtered_data.append(Aircraft(**item))

        return filtered_data

    def delete_aircrafts(self, filters: Dict[str, Any]) -> int:
        """Удаляет записи из файла по заданным критериям."""
        data = self._load_data()
        original_count = len(data)

        data = [
            item
            for item in data
            if not all(item.get(f"_{k}" if not k.startswith("_") else k) == v for k, v in filters.items())
        ]

        self._save_data(data)

        deleted_count = original_count - len(data)
        return deleted_count
