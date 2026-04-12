import json
import os

import pytest

from src.aircraft import Aircraft
from src.json_storage import JSONAircraftStorage

TEST_FILENAME = "test_aircrafts_storage.json"


@pytest.fixture(autouse=True)
def cleanup_test_file():
    """Удаляет тестовый файл до и после каждого теста."""

    if os.path.exists(TEST_FILENAME):
        os.remove(TEST_FILENAME)

    yield

    if os.path.exists(TEST_FILENAME):
        os.remove(TEST_FILENAME)


def test_storage_file_creation() -> None:
    """Проверяет, что хранилище создает файл, если его нет."""

    storage = JSONAircraftStorage(filename=TEST_FILENAME)

    assert os.path.exists(TEST_FILENAME) is True, "Файл хранилища не был создан."

    with open(TEST_FILENAME, "r") as f:
        data = json.load(f)
        assert data == [], "Файл должен быть инициализирован как пустой список []."


def test_storage_add_and_get() -> None:
    """Проверяет добавление самолета в хранилище и его последующее чтение."""
    storage = JSONAircraftStorage(filename=TEST_FILENAME)

    plane = Aircraft(icao24="abc123", callsign="TEST", origin_country="Testland", velocity=100, geo_altitude=5000)

    result = storage.add_aircraft(plane)

    assert result is True, "Метод add_aircraft должен вернуть True при успехе."

    # Получаем все самолеты из хранилища
    saved_planes = storage.get_aircrafts()

    assert len(saved_planes) == 1, "В хранилище должен быть один самолет."
    assert saved_planes[0].callsign == "TEST", "Позывной сохраненного самолета должен быть 'TEST'."


def test_storage_no_duplicates() -> None:
    """Проверяет, что хранилище не добавляет дубликаты самолетов."""
    storage = JSONAircraftStorage(filename=TEST_FILENAME)

    plane = Aircraft(icao24="abc123", callsign="TEST", origin_country="Testland", velocity=100, geo_altitude=5000)

    # Добавляем самолет первый раз (должно сработать)
    result_first = storage.add_aircraft(plane)

    # Пытаемся добавить тот же самолет второй раз (должно отклониться)
    result_second = storage.add_aircraft(plane)

    assert result_first is True, "Первое добавление должно быть успешным."
    assert result_second is False, "Второе добавление (дубликат) должно вернуть False."

    # Проверяем количество записей в файле
    saved_planes = storage.get_aircrafts()
    assert len(saved_planes) == 1, "В хранилище должен остаться только один уникальный самолет."


def test_storage_delete() -> None:
    """Проверяет удаление самолетов по фильтру."""
    storage = JSONAircraftStorage(filename=TEST_FILENAME)

    plane_canada = Aircraft(icao24="c1c1c1", callsign="CAN", origin_country="Canada", velocity=100, geo_altitude=5000)
    plane_usa = Aircraft(icao24="a2a2a2", callsign="USA", origin_country="USA", velocity=100, geo_altitude=5000)

    storage.add_aircraft(plane_canada)
    storage.add_aircraft(plane_usa)

    assert len(storage.get_aircrafts()) == 2

    deleted_count = storage.delete_aircrafts({"origin_country": "Canada"})

    assert deleted_count == 1, "Должен быть удален 1 самолет."

    remaining_planes = storage.get_aircrafts()
    assert len(remaining_planes) == 1
    assert remaining_planes[0].origin_country == "USA"
