from dataclasses import dataclass


@dataclass
class Aircraft:
    """
    Класс для представления информации о самолете.
    Использует __slots__ для оптимизации памяти.
    """

    # Использование __slots__ для экономии памяти
    __slots__ = ("_icao24", "_callsign", "_origin_country", "_velocity", "_geo_altitude")

    def __init__(self, icao24: str, callsign: str, origin_country: str, velocity: float, geo_altitude: float) -> None:
        """
        Инициализирует объект самолета с валидацией данных.
        """
        # Валидация и присвоение атрибутов через сеттеры (property)
        self.icao24 = icao24
        self.callsign = callsign
        self.origin_country = origin_country
        self.velocity = velocity
        self.geo_altitude = geo_altitude

    # --- Свойства и валидация (Приватные методы) ---

    @property
    def icao24(self) -> str:
        return self._icao24

    @icao24.setter
    def icao24(self, value: str) -> None:
        self._validate_hex_code(value)
        self._icao24 = value

    @property
    def callsign(self) -> str:
        return self._callsign

    @callsign.setter
    def callsign(self, value: str) -> None:
        self._validate_callsign(value)
        self._callsign = value.strip()  # Убираем лишние пробелы по краям

    @property
    def origin_country(self) -> str:
        return self._origin_country

    @origin_country.setter
    def origin_country(self, value: str) -> None:
        self._validate_country(value)
        self._origin_country = value.strip()

    @property
    def velocity(self) -> float:
        return self._velocity

    @velocity.setter
    def velocity(self, value: float) -> None:
        self._validate_velocity(value)
        self._velocity = float(value)

    @property
    def geo_altitude(self) -> float:
        return self._geo_altitude

    @geo_altitude.setter
    def geo_altitude(self, value: float) -> None:
        self._validate_altitude(value)
        self._geo_altitude = float(value)

    def _validate_hex_code(self, value: str) -> None:
        if not isinstance(value, str) or len(value) != 6 or not all(c in "0123456789abcdefABCDEF" for c in value):
            raise ValueError("ICAO24 должен быть строкой из 6 шестнадцатеричных символов.")

    def _validate_callsign(self, value: str) -> None:
        if not isinstance(value, str) or len(value.strip()) == 0 or len(value) > 10:
            raise ValueError("Callsign должен быть непустой строкой длиной до 10 символов.")

    def _validate_country(self, value: str) -> None:
        if not isinstance(value, str) or len(value.strip()) == 0:
            raise ValueError("Страна регистрации должна быть непустой строкой.")

    def _validate_velocity(self, value: float) -> None:
        try:
            val = float(value)
            if val < 0:
                raise ValueError("Скорость не может быть отрицательной.")
        except (TypeError, ValueError):
            raise ValueError("Скорость должна быть числом.")

    def _validate_altitude(self, value: float) -> None:
        """Проверяет, что высота является числом и не является аномально низкой."""

        try:
            val = float(value)
        except (TypeError, ValueError):
            raise ValueError("Высота должна быть числом.")

        if val < -100:
            raise ValueError("Высота полета слишком низкая.")

    # --- Методы сравнения ---

    # Сравнение по высоте (geo_altitude)
    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Aircraft):
            return NotImplemented
        return self.geo_altitude == other.geo_altitude

    def __lt__(self, other: object) -> bool:
        if not isinstance(other, Aircraft):
            return NotImplemented
        return self.geo_altitude < other.geo_altitude

    def __le__(self, other: object) -> bool:
        if not isinstance(other, Aircraft):
            return NotImplemented
        return self.geo_altitude <= other.geo_altitude

    def __gt__(self, other: object) -> bool:
        if not isinstance(other, Aircraft):
            return NotImplemented
        return self.geo_altitude > other.geo_altitude

    def __ge__(self, other: object) -> bool:
        if not isinstance(other, Aircraft):
            return NotImplemented
        return self.geo_altitude >= other.geo_altitude

    # Для удобства вывода информации об объекте
    def __repr__(self) -> str:
        return (
            f"Aircraft(callsign='{self.callsign}', country='{self.origin_country}', "
            f"velocity={self.velocity:.1f} м/с, altitude={self.geo_altitude:.1f} м)"
        )
