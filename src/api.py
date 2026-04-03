from typing import Any, Dict, Optional

import requests

from src.aircraft import Aircraft
from src.api_base import APIAdapterBase

print("--- ФАЙЛ API.PY БЫЛ ЗАГРУЖЕН И ИСПОЛНЯЕТСЯ ---")


class APIAdapter(APIAdapterBase):
    """
    Класс для работы с API Nominatim и OpenSky.
    """

    def __init__(self) -> None:
        self.openstreetmap_url = "https://nominatim.openstreetmap.org/search"
        self.opensky_url = "https://opensky-network.org/api/states/all?"
        self.aeroplanes: Optional[Dict[str, Any]] = None

    def get_country_coordinates(self, country: str) -> Dict[str, Any] | None:
        """Получает координаты страны через Nominatim."""
        headers = {"User-Agent": "PlaneTrackerApp/2.0 (Python Educational Project; contact@example.com)"}
        params = {
            "country": country,
            "format": "json",
            "limit": 1,
        }

        try:
            response = requests.get(self.openstreetmap_url, params=params, headers=headers, timeout=10)

            # --- ОТЛАДКА ---
            print(f"[DEBUG] Nominatim Status Code: {response.status_code}")
            if response.status_code != 200:
                # Покажем начало текста ошибки, если он есть
                print(f"[DEBUG] Nominatim Response Text: {response.text[:400]}")

            if response.status_code == 200:
                data = response.json()
                if data and isinstance(data, list) and len(data) > 0:
                    return data[0]
                else:
                    print(f"[DEBUG] Предупреждение: Страна '{country}' не найдена в ответе.")
                    return None  # Явно возвращаем None, если страна не найдена

        except requests.exceptions.RequestException as e:
            print(f"[DEBUG] Сетевая ошибка при запросе к Nominatim: {e}")
            return None

        return None

    def _safe_get(self, url: str, params: dict) -> Dict[str, Any] | None:
        """Приватный метод для безопасного GET-запроса."""
        try:
            response = requests.get(url, params=params, timeout=10)
            if response.status_code == 200:
                return response.json()
            else:
                print(f"[DEBUG] OpenSky Status Code: {response.status_code}")
                return None
        except requests.exceptions.RequestException as e:
            print(f"[DEBUG] Сетевая ошибка при запросе к OpenSky: {e}")
        return None

    def get_aircrafts_in_area(self, lamin: str, lamax: str, lomin: str, lomax: str) -> Dict[str, Any] | None:
        """Получает самолеты в заданной области."""
        params = {
            "lamin": lamin,
            "lamax": lamax,
            "lomin": lomin,
            "lomax": lomax,
        }
        return self._safe_get(self.opensky_url, params)

    def parse_raw_data(self, raw_data: Dict[str, Any]) -> list[Aircraft]:
        """Парсит сырые данные в объекты Aircraft."""
        aircrafts_list = []
        states = raw_data.get("states", [])

        for state in states:
            try:
                aircraft = Aircraft(
                    icao24=str(state[0]),
                    callsign=str(state[1]).strip(),
                    origin_country=str(state[2]),
                    velocity=float(state[9]) if state[9] is not None else 0.0,
                    geo_altitude=float(state[13]) if state[13] is not None else 0.0,
                )
                aircrafts_list.append(aircraft)
            except (IndexError, ValueError, TypeError):
                continue
        return aircrafts_list

    def get_aircrafts_by_country(self, country: str) -> Optional[list[Aircraft]]:
        """Главный метод для получения самолетов по стране."""
        country_data = self.get_country_coordinates(country)

        # Если координаты получены успешно
        if isinstance(country_data, dict) and "boundingbox" in country_data:
            bbox = country_data["boundingbox"]

            # Запрашиваем самолеты в этих координатах
            raw_data = self.get_aircrafts_in_area(bbox[0], bbox[1], bbox[2], bbox[3])

            # Если данные от OpenSky получены
            if raw_data and "states" in raw_data:
                return self.parse_raw_data(raw_data)

        # Если что-то пошло не так (страна не найдена или нет данных)
        return []
