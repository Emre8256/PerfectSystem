import sqlite3
import os

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_PATH = os.path.join(BASE_DIR, "database", "veri_tapinagi.db")


def get_db_connection():
    try:
        return sqlite3.connect(DB_PATH, timeout=5)
    except sqlite3.Error as e:
        print("❌ Database connection error (temp):", e)
        return None


def print_summary():
    conn = get_db_connection()
    if conn is None:
        return

    cursor = conn.cursor()

    print(f"📂 Veritabanı: {DB_PATH}\n")

    try:
        cursor.execute("SELECT COUNT(*) FROM members;")
        members_count = cursor.fetchone()[0]

        cursor.execute("SELECT COUNT(*) FROM quarantine_members;")
        quarantine_count = cursor.fetchone()[0]

        print(f"👥 members tablosu kayıt sayısı        : {members_count}")
        print(f"🚨 quarantine_members kayıt sayısı    : {quarantine_count}\n")

        print("📚 Son 5 üye (members):")
        cursor.execute(
            """
            SELECT id, uye_no, ad, soyad, email
            FROM members
            ORDER BY id DESC
            LIMIT 5;
            """
        )
        for row in cursor.fetchall():
            print("  ", row)

        print("\n🚨 Son 5 karantinaya alınan üye:")
        cursor.execute(
            """
            SELECT id, original_id, uye_no, ad, soyad, reason
            FROM quarantine_members
            ORDER BY id DESC
            LIMIT 5;
            """
        )
        for row in cursor.fetchall():
            print("  ", row)

    except sqlite3.Error as e:
        print("❌ Query error (temp):", e)
    finally:
        conn.close()


if __name__ == "__main__":
    print_summary()
