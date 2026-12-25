import sqlite3
from pathlib import Path


schema_path = Path(__file__).resolve().parent / "data" / "schema.sql"

db = sqlite3.connect(":memory:")
db.execute("PRAGMA foreign_keys = ON")
db.executescript(schema_path.read_text(encoding="utf-8"))

db.executemany(
    """
    INSERT INTO equipment
        (id, inventory_number, name, equipment_type,
         department, manufacture_year, condition)
    VALUES (?, ?, ?, ?, ?, ?, ?)
    """,
    [
        (1, "EQ-001", "Компрессор", "Пневматика", "Цех №1", 2020, "needs_repair"),
        (2, "EQ-002", "Станок", "Станок", "Цех №2", 2018, "working"),
        (3, "EQ-003", "Конвейер", "Транспорт", "Склад", 2023, "working"),
    ],
)

db.executemany(
    """
    INSERT INTO maintenance_request
        (number, equipment_id, description, priority, status)
    VALUES (?, ?, ?, ?, ?)
    """,
    [
        ("REQ-001", 1, "Проверить давление", "high", "new"),
        ("REQ-002", 1, "Заменить фильтр", "critical", "in_progress"),
        ("REQ-003", 2, "Плановый осмотр", "low", "completed"),
    ],
)

queries = [
    (
        "1. Заявки по приоритету",
        """
        SELECT number, priority, status
        FROM maintenance_request
        ORDER BY CASE priority
            WHEN 'critical' THEN 1
            WHEN 'high' THEN 2
            WHEN 'medium' THEN 3
            WHEN 'low' THEN 4
            ELSE 5
        END, number
        """,
    ),
    (
        "2. Количество заявок по статусам",
        """
        SELECT status, COUNT(*) AS request_count
        FROM maintenance_request
        GROUP BY status
        ORDER BY status
        """,
    ),
    (
        "3. Оборудование без активных заявок",
        """
        SELECT e.inventory_number, e.name
        FROM equipment AS e
        WHERE NOT EXISTS (
            SELECT 1
            FROM maintenance_request AS r
            WHERE r.equipment_id = e.id
              AND r.status IN ('new', 'in_progress')
        )
        ORDER BY e.inventory_number
        """,
    ),
    (
        "4. Рейтинг оборудования по числу заявок",
        """
        SELECT e.inventory_number, e.name, COUNT(r.id) AS request_count
        FROM equipment AS e
        LEFT JOIN maintenance_request AS r ON r.equipment_id = e.id
        GROUP BY e.id, e.inventory_number, e.name
        ORDER BY request_count DESC, e.inventory_number
        """,
    ),
]

for title, sql in queries:
    print(f"\n{title}")
    for row in db.execute(sql):
        print(row)

db.close()