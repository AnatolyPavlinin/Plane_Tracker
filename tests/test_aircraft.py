import pytest

from src.aircraft import Aircraft


def test_aircraft_comparison() -> None:
    """Проверяет методы сравнения (__gt__, __lt__)"""

    plane_high = Aircraft(
        icao24="aabbcc", callsign="HIGH1", origin_country="Testland", velocity=200, geo_altitude=10000
    )
    plane_low = Aircraft(icao24="aaddff", callsign="LOW1", origin_country="Testland", velocity=200, geo_altitude=5000)
    plane_same = Aircraft(
        icao24="112233", callsign="SAME1", origin_country="Testland", velocity=200, geo_altitude=10000
    )

    # Проверка "выше"
    assert plane_high > plane_low, "Самолет с большей высотой должен быть 'больше'"

    # Проверка "ниже"
    assert plane_low < plane_high, "Самолет с меньшей высотой должен быть 'меньше'"

    # Проверка "равно"
    assert plane_high == plane_same, "Самолеты с одинаковой высотой должны быть равны"


def test_aircraft_valid_creation() -> None:
    """Проверяет, что самолет создается с корректными данными."""
    plane = Aircraft(icao24="aabbcc", callsign="AAL123", origin_country="USA", velocity=250.5, geo_altitude=12000)

    assert plane.icao24 == "aabbcc"
    assert plane.callsign == "AAL123"
    assert plane.origin_country == "USA"
    assert plane.velocity == 250.5
    assert plane.geo_altitude == 12000


def test_aircraft_invalid_altitude() -> None:
    """Проверяет, что ValueError возникает при некорректной высоте."""
    with pytest.raises(ValueError) as excinfo:

        invalid_plane = Aircraft(
            icao24="aabbcc", callsign="AAL123", origin_country="USA", velocity=250, geo_altitude=-500
        )

    assert str(excinfo.value) == "Высота полета слишком низкая."


def test_aircraft_invalid_icao() -> None:
    """Проверяет, что ValueError возникает при некорректном ICAO коде."""
    with pytest.raises(ValueError) as excinfo:

        invalid_plane = Aircraft(
            icao24="aabbc", callsign="AAL123", origin_country="USA", velocity=250, geo_altitude=1000
        )

    assert "ICAO24 должен быть строкой из 6 шестнадцатеричных символов" in str(excinfo.value)
