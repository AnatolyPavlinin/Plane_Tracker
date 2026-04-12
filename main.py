import json
from src.api import APIAdapter
from src.json_storage import JSONAircraftStorage
from src.aircraft import Aircraft


def print_plane_info(plane: Aircraft) -> None:
    """Вспомогательная функция для красивого вывода информации о самолете."""
    print(f"✈️ Позывной: {plane.callsign}")
    print(f"   Страна регистрации: {plane.origin_country}")
    print(f"   Высота полета: {plane.geo_altitude:,.0f} м")
    print(f"   Скорость: {plane.velocity * 3.6:,.1f} км/ч")  # Переводим м/с в км/ч для удобства
    print("-" * 20)


def main_menu() -> None:
    """
    Главная функция для взаимодействия с пользователем через консоль.
    Использует паттерн Singleton для создания экземпляров классов.
    """
    # Создаем экземпляры классов один раз при запуске программы
    api = APIAdapter()
    storage = JSONAircraftStorage()

    while True:
        print("\n===== Мониторинг воздушного пространства =====")
        print("1. Запросить данные о самолетах в стране")
        print("2. Показать топ-N самолетов по высоте из хранилища")
        print("3. Найти самолеты по стране регистрации в хранилище")
        print("4. Выход")

        choice = input("Выберите действие (1-4): ").strip()

        # --- Вариант 1: Запрос данных с API ---
        if choice == '1':
            country = input("Введите название страны (например, Canada): ").strip()
            if not country:
                print("Название страны не может быть пустым.")
                continue

            print(f"Запрос данных для страны '{country}'...")


            planes_data = api.get_aircrafts_by_country(country)

            if isinstance(planes_data, list):
                # Если это список (даже если он пустой), ошибки сети не было
                if len(planes_data) == 0:
                    print("Самолеты над этой страной в данный момент отсутствуют.")
                else:
                    # Если список не пустой - успех!
                    print(f"\nПолучено {len(planes_data)} самолетов.")
                    save_choice = input("Сохранить полученные данные в файл? (y/n): ").lower()
                    if save_choice == 'y':
                        saved_count = 0
                        for plane in planes_data:
                            if storage.add_aircraft(plane):
                                saved_count += 1
                        print(f"Успешно сохранено {saved_count} новых записей.")
            else:
                # Если planes_data - это не список (например, все еще None), значит была критическая ошибка
                print("⚠️ Не удалось получить данные от сервера. Проверьте интернет-соединение.")

        # --- Вариант 2: Топ-N самолетов по высоте ---
        elif choice == '2':
            n = input("Введите количество самолетов в топе (N): ")

            if not n.isdigit() or int(n) <= 0:
                print("Пожалуйста, введите положительное целое число.")
                continue

            n = int(n)
            planes = storage.get_aircrafts()

            if not planes:
                print("В хранилище нет данных о самолетах.")
                continue

            # Сортируем список объектов
            sorted_planes = sorted(planes, key=lambda x: x.geo_altitude, reverse=True)

            print(f"\nТоп-{n} самых высоко летящих самолетов:")
            for plane in sorted_planes[:n]:
                print_plane_info(plane)

        # --- Вариант 3: Фильтр по стране регистрации ---
        elif choice == '3':
            country = input("Введите страну регистрации (например, Switzerland): ").strip()

            if not country:
                print("Название страны не может быть пустым.")
                continue

            # Используем фильтрацию, реализованную в методе get_aircrafts
            found_planes = storage.get_aircrafts(filters={'origin_country': country})

            if not found_planes:
                print(f"Самолетов из страны '{country}' в хранилище не найдено.")
                continue

            print(f"\nНайдено {len(found_planes)} самолетов из {country}:")
            for plane in found_planes:
                print_plane_info(plane)

        # --- Вариант 4: Выход ---
        elif choice == '4':
            print("Завершение работы. До свидания!")
            break

        else:
            print("Неверный выбор. Пожалуйста, введите число от 1 до 4.")


if __name__ == "__main__":
    main_menu()