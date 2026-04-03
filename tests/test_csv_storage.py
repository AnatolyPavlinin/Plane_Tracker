import os

import pytest

from src.aircraft import Aircraft
from src.csv_storage import CSVAircraftStorage

TEST_FILENAME = "test_aircrafts.csv"


@pytest.fixture(autouse=True)
def cleanup_test_file():
    """Удаляет тестовый CSV-файл до и после каждого теста."""
    if os.path.exists(TEST_FILENAME):
        os.remove(TEST_FILENAME)
    yield
    if os.path.exists(TEST_FILENAME):
        os.remove(TEST_FILENAME)


def test_csv_storage_file_creation() -> None:
    """Проверяет, что CSV-хранилище создает файл с заголовками."""
    storage = CSVAircraftStorage(filename=TEST_FILENAME)

    assert os.path.exists(TEST_FILENAME), "CSV-файл не был создан."


def test_csv_storage_add_and_get() -> None:
    """Проверяет добавление самолета в CSV-хранилище и его чтение."""
    storage = CSVAircraftStorage(filename=TEST_FILENAME)

    plane = Aircraft(icao24="abc999", callsign="CSV_TEST", origin_country="Testland", velocity=150, geo_altitude=6000)

    result = storage.add_aircraft(plane)

    assert result is True, "Добавление в CSV не удалось."

    saved_planes = storage.get_aircrafts()

    assert len(saved_planes) == 1, "В CSV-хранилище должен быть один самолет."
    assert saved_planes[0].callsign == "CSV_TEST", "Позывной в CSV не совпал."


def test_csv_storage_no_duplicates() -> None:
    """Проверяет, что CSV-хранилище не добавляет дубликаты."""
    storage = CSVAircraftStorage(filename=TEST_FILENAME)

    plane = Aircraft(icao24="abc999", callsign="CSV_TEST", origin_country="Testland", velocity=150, geo_altitude=6000)

    result_first = storage.add_aircraft(plane)
    result_second = storage.add_aircraft(plane)  # Пробуем добавить еще раз

    assert result_first is True
    assert result_second is False

    saved_planes = storage.get_aircrafts()
    assert len(saved_planes) == 1


def test_csv_storage_delete() -> None:
    """Проверяет удаление самолетов из CSV."""
    storage = CSVAircraftStorage(filename=TEST_FILENAME)

    plane_canada = Aircraft(
        icao24="c9c9c9", callsign="CAN_CSV", origin_country="Canada", velocity=150, geo_altitude=6000
    )
    plane_usa = Aircraft(icao24="a9a9a9", callsign="USA_CSV", origin_country="USA", velocity=150, geo_altitude=6000)

    storage.add_aircraft(plane_canada)
    storage.add_aircraft(plane_usa)

    assert len(storage.get_aircrafts()) == 2

    deleted_count = storage.delete_aircrafts({"origin_country": "Canada"})

    assert deleted_count == 1

    remaining_planes = storage.get_aircrafts()
    assert len(remaining_planes) == 1
    assert remaining_planes[0].origin_country == "USA"
