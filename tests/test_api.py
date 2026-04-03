from unittest.mock import Mock, patch

import pytest

from src.api import APIAdapter


# --- Фикстура для создания объекта API ---
@pytest.fixture
def api_adapter():
    """Фикстура, которая возвращает экземпляр APIAdapter."""
    return APIAdapter()


def test_get_country_coordinates_success(api_adapter: APIAdapter) -> None:
    """
    Тестирует get_country_coordinates при успешном ответе от сервера.
    Использует 'mock.patch' для подмены requests.get.
    """

    mock_response_data = [
        {"place_id": 123, "boundingbox": ["40.0", "45.0", "-75.0", "-70.0"], "display_name": "Canada"}
    ]

    mock_response = Mock()
    mock_response.status_code = 200
    mock_response.json.return_value = mock_response_data

    with patch("requests.get", return_value=mock_response) as mock_get:

        result = api_adapter.get_country_coordinates("Canada")

        assert mock_get.call_count == 1, "Запрос к серверу должен быть выполнен один раз."

        mock_get.assert_called_with(
            api_adapter.openstreetmap_url,
            params={"country": "Canada", "format": "json", "limit": 1},
            headers={"User-Agent": "PlaneTrackerApp/2.0 (Python Educational Project; contact@example.com)"},
            timeout=10,
        )

        assert result == mock_response_data[0], "Метод должен вернуть данные из ответа сервера."


def test_get_country_coordinates_not_found(api_adapter: APIAdapter) -> None:
    """
    Тестирует get_country_coordinates, когда страна не найдена.
    Сервер отвечает статусом 200, но возвращает пустой список.
    """

    mock_response_data: list[dict] = []

    mock_response = Mock()
    mock_response.status_code = 200  # Статус все еще "ОК", но данных нет
    mock_response.json.return_value = mock_response_data

    with patch("requests.get", return_value=mock_response):

        result = api_adapter.get_country_coordinates("NonExistentCountry")

        assert result is None, "Если страна не найдена, метод должен вернуть None."

        args, kwargs = mock_response.mock_calls[0][1], mock_response.mock_calls[0][2]


def test_get_aircrafts_by_country_success(api_adapter: APIAdapter) -> None:
    """
    Тестирует get_aircrafts_by_country при успешном сценарии.
    Подделывает ответы от Nominatim (координаты) и OpenSky (данные о самолетах).
    """

    mock_nominatim_response = Mock()
    mock_nominatim_response.status_code = 200
    mock_nominatim_response.json.return_value = [
        {"boundingbox": ["40.0", "45.0", "-75.0", "-70.0"]}  # Координаты для поиска
    ]

    mock_opensky_response = Mock()
    mock_opensky_response.status_code = 200
    mock_opensky_response.json.return_value = {
        "states": [
            [
                "4b1812",
                "SWR438A ",
                "Switzerland",
                None,
                None,
                51.0888,
                -0.0168,
                4267.2,
                False,
                189.7,
                129.39,
                14.63,
                None,
                4282.44,
                "2061",
                False,
                0,
            ]
        ]
    }

    with patch("requests.get") as mock_get:

        mock_get.side_effect = [mock_nominatim_response, mock_opensky_response]

        result = api_adapter.get_aircrafts_by_country("Canada")

        assert isinstance(result, list), "Результат должен быть списком объектов Aircraft."

        assert len(result) == 1, "Должен быть найден один самолет."

        plane = result[0]
        assert plane.callsign == "SWR438A", "Позывной должен быть 'SWR438A'."
        assert plane.origin_country == "Switzerland", "Страна регистрации должна быть 'Switzerland'."
