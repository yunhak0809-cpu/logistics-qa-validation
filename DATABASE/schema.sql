CREATE TABLE warehouses (
    warehouse_id INTEGER PRIMARY KEY,
    warehouse_name TEXT NOT NULL UNIQUE
);

CREATE TABLE carriers (
    carrier_id INTEGER PRIMARY KEY,
    carrier_name TEXT NOT NULL UNIQUE
);

CREATE TABLE inventory (
    item_code TEXT PRIMARY KEY,
    item_name TEXT NOT NULL,
    warehouse_name TEXT NOT NULL,
    quantity INTEGER NOT NULL
);

CREATE TABLE inbound (
    inbound_id INTEGER PRIMARY KEY,
    item_code TEXT NOT NULL,
    item_name TEXT NOT NULL,
    warehouse_name TEXT NOT NULL,
    quantity INTEGER NOT NULL,
    inbound_date TEXT NOT NULL,
    inbound_status TEXT
);

CREATE TABLE outbound (
    outbound_id INTEGER PRIMARY KEY,
    item_code TEXT NOT NULL,
    warehouse_name TEXT NOT NULL,
    quantity INTEGER NOT NULL,
    carrier_name TEXT,
    tracking_number TEXT,
    outbound_date TEXT NOT NULL,
    outbound_status TEXT
);

CREATE TABLE returns (
    return_id INTEGER PRIMARY KEY,
    outbound_id INTEGER NOT NULL,
    item_code TEXT NOT NULL,
    return_quantity INTEGER NOT NULL,
    return_reason TEXT,
    return_date TEXT NOT NULL,
    process_status TEXT
);