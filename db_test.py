#!/usr/bin/env python3
"""
Скрипт сравнения таблиц profile_choice между двумя базами данных
Использование: python compare_databases.py
"""

import sqlite3
from datetime import datetime
from pathlib import Path

# 🔧 Настройки
BACKUP_DB = Path(__file__).parent / 'backup.db'
CURRENT_DB = Path(__file__).parent / 'current.db'


def connect_db(db_path):
    """Подключение к базе данных"""
    if not db_path.exists():
        raise FileNotFoundError(f"База данных не найдена: {db_path}")

    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row  # Доступ к колонкам по имени
    return conn


def get_profile_choices(conn):
    """
    Получение всех записей profile_choice с данными профилей
    Возвращает dict: {person_id: {first_choice, second_choice, third_choice}}
    """
    query = """
    SELECT 
        pc.person_id,
        pc.first_choice_id,
        pc.second_choice_id,
        pc.third_choice_id,
        p1.name as first_choice_name,
        p2.name as second_choice_name,
        p3.name as third_choice_name
    FROM profile_choices pc
    LEFT JOIN class_profiles p1 ON pc.first_choice_id = p1.id
    LEFT JOIN class_profiles p2 ON pc.second_choice_id = p2.id
    LEFT JOIN class_profiles p3 ON pc.third_choice_id = p3.id
    WHERE pc.person_id IS NOT NULL
    """

    cursor = conn.execute(query)
    rows = cursor.fetchall()

    choices = {}
    for row in rows:
        choices[row['person_id']] = {
            'first_choice_id': row['first_choice_id'],
            'second_choice_id': row['second_choice_id'],
            'third_choice_id': row['third_choice_id'],
            'first_choice_name': row['first_choice_name'],
            'second_choice_name': row['second_choice_name'],
            'third_choice_name': row['third_choice_name']
        }

    return choices


def get_person_info(conn, person_id):
    """Получение ФИО ученика по ID"""
    query = "SELECT surname, name, patro FROM com_persons WHERE id = ?"
    cursor = conn.execute(query, (person_id,))
    row = cursor.fetchone()

    if row:
        return f"{row['surname']} {row['name']} {row['patro']}"
    return f"ID: {person_id}"


def compare_databases():
    """Основная функция сравнения"""
    print("=" * 80)
    print("🔍 СРАВНЕНИЕ БАЗ ДАННЫХ: profile_choice")
    print("=" * 80)
    print(f"📁 Backup:  {BACKUP_DB}")
    print(f"📁 Current: {CURRENT_DB}")
    print(f"🕐 Время:   {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 80)

    # Подключение к базам
    try:
        backup_conn = connect_db(BACKUP_DB)
        current_conn = connect_db(CURRENT_DB)
    except FileNotFoundError as e:
        print(f"❌ Ошибка: {e}")
        return

    # Получение данных
    print("\n📊 Загрузка данных...")
    backup_choices = get_profile_choices(backup_conn)
    current_choices = get_profile_choices(current_conn)

    print(f"✅ В backup.db:  {len(backup_choices)} записей")
    print(f"✅ В current.db: {len(current_choices)} записей")

    # 🔍 Сравнение
    backup_ids = set(backup_choices.keys())
    current_ids = set(current_choices.keys())

    # Новые записи (есть в current, нет в backup)
    new_choices = current_ids - backup_ids

    # Удалённые записи (есть в backup, нет в current)
    deleted_choices = backup_ids - current_ids

    # Общие записи (для проверки изменений)
    common_ids = backup_ids & current_ids

    # Изменённые записи
    changed_choices = []
    for person_id in common_ids:
        backup = backup_choices[person_id]
        current = current_choices[person_id]

        # Сравниваем ID выборов (это надёжнее чем названия)
        if (backup['first_choice_id'] != current['first_choice_id'] or
                backup['second_choice_id'] != current['second_choice_id'] or
                backup['third_choice_id'] != current['third_choice_id']):
            changed_choices.append({
                'person_id': person_id,
                'backup': backup,
                'current': current
            })

    # 📋 Вывод результатов
    print("\n" + "=" * 80)
    print("📋 РЕЗУЛЬТАТЫ СРАВНЕНИЯ")
    print("=" * 80)

    # 1. Новые выборы
    if new_choices:
        print(f"\n✅ НОВЫЕ ВЫБОРЫ ({len(new_choices)}):")
        print("-" * 80)
        for person_id in sorted(new_choices):
            fio = get_person_info(current_conn, person_id)
            choice = current_choices[person_id]
            print(f"  👤 {fio} (ID: {person_id})")
            if choice['first_choice_name']:
                print(f"     1 приоритет: {choice['first_choice_name']}")
            if choice['second_choice_name']:
                print(f"     2 приоритет: {choice['second_choice_name']}")
            if choice['third_choice_name']:
                print(f"     3 приоритет: {choice['third_choice_name']}")
            print()
    else:
        print("\n⚪ Новых выборов не обнаружено")

    # 2. Изменённые выборы
    if changed_choices:
        print(f"\n🔄 ИЗМЕНЁННЫЕ ВЫБОРЫ ({len(changed_choices)}):")
        print("-" * 80)
        for change in changed_choices:
            person_id = change['person_id']
            fio = get_person_info(current_conn, person_id)
            backup = change['backup']
            current = change['current']

            print(f"  👤 {fio} (ID: {person_id})")

            # 1 приоритет
            if backup['first_choice_id'] != current['first_choice_id']:
                old_name = backup['first_choice_name'] or 'не выбран'
                new_name = current['first_choice_name'] or 'не выбран'
                print(f"     1 приоритет: {old_name} → {new_name}")

            # 2 приоритет
            if backup['second_choice_id'] != current['second_choice_id']:
                old_name = backup['second_choice_name'] or 'не выбран'
                new_name = current['second_choice_name'] or 'не выбран'
                print(f"     2 приоритет: {old_name} → {new_name}")

            # 3 приоритет
            if backup['third_choice_id'] != current['third_choice_id']:
                old_name = backup['third_choice_name'] or 'не выбран'
                new_name = current['third_choice_name'] or 'не выбран'
                print(f"     3 приоритет: {old_name} → {new_name}")

            print()
    else:
        print("\n⚪ Изменённых выборов не обнаружено")

    # 3. Удалённые выборы
    if deleted_choices:
        print(f"\n❌ УДАЛЁННЫЕ ВЫБОРЫ ({len(deleted_choices)}):")
        print("-" * 80)
        for person_id in sorted(deleted_choices):
            fio = get_person_info(backup_conn, person_id)
            choice = backup_choices[person_id]
            print(f"  👤 {fio} (ID: {person_id})")
            if choice['first_choice_name']:
                print(f"     1 приоритет: {choice['first_choice_name']}")
            if choice['second_choice_name']:
                print(f"     2 приоритет: {choice['second_choice_name']}")
            if choice['third_choice_name']:
                print(f"     3 приоритет: {choice['third_choice_name']}")
            print()
    else:
        print("\n⚪ Удалённых выборов не обнаружено")

    # 📊 Итоговая статистика
    print("\n" + "=" * 80)
    print("📊 ИТОГОВАЯ СТАТИСТИКА")
    print("=" * 80)
    print(f"  Всего записей в backup.db:  {len(backup_choices)}")
    print(f"  Всего записей в current.db: {len(current_choices)}")
    print(f"  ➕ Новых:           {len(new_choices)}")
    print(f"  🔄 Изменённых:      {len(changed_choices)}")
    print(f"  ➖ Удалённых:        {len(deleted_choices)}")
    print(f"  ✅ Без изменений:   {len(common_ids) - len(changed_choices)}")
    print("=" * 80)

    # Закрываем подключения
    backup_conn.close()
    current_conn.close()

    # Возвращаем код выхода (0 = нет изменений, 1 = есть изменения)
    if new_choices or changed_choices or deleted_choices:
        print("\n⚠️  ОБНАРУЖЕНЫ ИЗМЕНЕНИЯ!")
        return 1
    else:
        print("\n✅ ИЗМЕНЕНИЙ НЕ ОБНАРУЖЕНО")
        return 0


if __name__ == '__main__':
    exit_code = compare_databases()
    exit(exit_code)