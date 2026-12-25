CREATE TABLE IF NOT EXISTS equipment (
    id INTEGER PRIMARY KEY,
    inventory_number TEXT NOT NULL UNIQUE,
    name TEXT NOT NULL,
    equipment_type TEXT NOT NULL,
    department TEXT NOT NULL,
    manufacture_year INTEGER NOT NULL,
    condition TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS maintenance_request (
    id INTEGER PRIMARY KEY,
    number TEXT NOT NULL UNIQUE,
    equipment_id INTEGER NOT NULL,
    description TEXT NOT NULL,
    priority TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'new',
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (equipment_id) REFERENCES equipment(id)
);