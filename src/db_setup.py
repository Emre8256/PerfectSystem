import sqlite3
import os

# -------------------------------------------------
# Proje kök dizinini ve veritabanı yolunu ayarla
# -------------------------------------------------
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_DIR = os.path.join(BASE_DIR, "database")
DB_PATH = os.path.join(DB_DIR, "veri_tapinagi.db")


def create_database_and_tables():
    """
    Kütüphane üyelik sistemi için veritabanını ve tabloları oluşturur.
    - members           : ana üyelik tablosu
    - quarantine_members: şüpheli / hatalı üyelerin karantinaya alındığı tablo
    """
    # database klasörü yoksa oluştur
    os.makedirs(DB_DIR, exist_ok=True)

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    # Ana üyelik tablosu
    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS members (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            uye_no      TEXT NOT NULL UNIQUE,
            ad          TEXT NOT NULL,
            soyad       TEXT NOT NULL,
            email       TEXT NOT NULL UNIQUE,
            telefon     TEXT NOT NULL,
            adres       TEXT,
            aciklama    TEXT,
            created_at  TEXT NOT NULL
        );
        """
    )

    # Karantinaya alınan üyeler
    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS quarantine_members (
            id              INTEGER PRIMARY KEY AUTOINCREMENT,
            original_id     INTEGER NOT NULL,
            uye_no          TEXT,
            ad              TEXT,
            soyad           TEXT,
            email           TEXT,
            telefon         TEXT,
            adres           TEXT,
            aciklama        TEXT,
            reason          TEXT NOT NULL,
            quarantined_at  TEXT NOT NULL
        );
        """
    )

    conn.commit()
    conn.close()

    print("✅ Veritabanı ve tablolar oluşturuldu / kontrol edildi.")
    print("Veritabanı yolu:", DB_PATH)


if __name__ == "__main__":
    create_database_and_tables()
