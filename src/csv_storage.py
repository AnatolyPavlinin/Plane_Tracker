import csv
import os
from typing import Any, Dict, List, Optional

from src.aircraft import Aircraft
from src.storage_base import AircraftStorageBase


class CSVAircraftStorage(AircraftStorageBase):
    """
    Класс для работы с данными о самолетах в формате CSV.
    """

    def __init__(self, filename: str = "aircrafts.csv") -> None:
        self.__filename = filename
        self._initialize_file()

    def _initialize_file(self) -> None:
        """Создает файл с заголовками, если его нет."""
        if not os.path.exists(self.__filename):
            with open(self.__filename, "w", newline="", encoding="utf-8") as f:
                writer = csv.writer(f)
                writer.writerow(["icao24", "callsign", "origin_country", "velocity", "geo_altitude"])

    def add_aircraft(self, aircraft: Aircraft) -> bool:
        existing_icaos = set()
        if os.path.getsize(self.__filename) > 0:
            with open(self.__filename, "r", encoding="utf-8") as f:
                reader = csv.DictReader(f)
                for row in reader:
                    existing_icaos.add(row["icao24"])

        if aircraft.icao24 not in existing_icaos:
            with open(self.__filename, "a", newline="", encoding="utf-8") as f:
                writer = csv.writer(f)
                writer.writerow(
                    [
                        aircraft.icao24,
                        aircraft.callsign,
                        aircraft.origin_country,
                        aircraft.velocity,
                        aircraft.geo_altitude,
                    ]
                )
            return True
        return False

    def get_aircrafts(self, filters: Optional[Dict[str, Any]] = None) -> List[Aircraft]:
        aircrafts = []
        with open(self.__filename, "r", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for row in reader:
                # CSV читает все как строки, нужно привести числа к float
                try:
                    plane = Aircraft(
                        icao24=row["icao24"],
                        callsign=row["callsign"],
                        origin_country=row["origin_country"],
                        velocity=float(row["velocity"]),
                        geo_altitude=float(row["geo_altitude"]),
                    )
                    aircrafts.append(plane)
                except (ValueError, KeyError):
                    continue

        if filters:
            return [a for a in aircrafts if all(str(getattr(a, key)) == str(value) for key, value in filters.items())]

        return aircrafts

    def delete_aircrafts(self, filters: Dict[str, Any]) -> int:
        # Для удаления в CSV нужно перечитать весь файл и перезаписать его
        aircrafts = self.get_aircrafts()
        original_count = len(aircrafts)

        filtered_aircrafts = [
            a for a in aircrafts if not all(str(getattr(a, k)) == str(v) for k, v in filters.items())
        ]

        with open(self.__filename, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(["icao24", "callsign", "origin_country", "velocity", "geo_altitude"])
            for a in filtered_aircrafts:
                writer.writerow([a.icao24, a.callsign, a.origin_country, a.velocity, a.geo_altitude])

        return original_count - len(filtered_aircrafts)
