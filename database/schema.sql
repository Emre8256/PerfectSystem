CREATE TABLE IF NOT EXISTS members (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    uye_no TEXT NOT NULL UNIQUE,
    ad TEXT NOT NULL,
    soyad TEXT NOT NULL,
    email TEXT NOT NULL UNIQUE,
    telefon TEXT NOT NULL,
    adres TEXT,
    aciklama TEXT,
    created_at TEXT NOT NULL
);
