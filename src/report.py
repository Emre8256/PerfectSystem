import sqlite3
import os

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_PATH = os.path.join(BASE_DIR, "database", "veri_tapinagi.db")


def sistem_raporu():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    # 1. Genel İstatistikler
    cursor.execute("SELECT COUNT(*) FROM members")
    aktif = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM quarantine_members")
    karantina = cursor.fetchone()[0]

    print("-" * 40)
    print(f"📊 SİSTEM DURUM RAPORU")
    print("-" * 40)
    print(f"✅ Aktif Üye Sayısı    : {aktif}")
    print(f"🚨 Karantina Sayısı    : {karantina}")
    print(f"📈 Toplam İşlem Geren : {aktif + karantina}")
    print("-" * 40)

    # 2. Veri Bütünlüğü (ID Eşleşme Raporu)
    print("\n🔍 SON KARANTİNA EŞLEŞMELERİ (Veri Bütünlüğü Check):")
    cursor.execute("""
        SELECT original_id, uye_no, reason, quarantined_at 
        FROM quarantine_members 
        ORDER BY id DESC LIMIT 5
    """)

    rows = cursor.fetchall()
    if rows:
        for row in rows:
            print(f"📌 Original ID: {row[0]} | Üye No: {row[1]} | Sebep: {row[2][:30]}...")
    else:
        print("Karantina tablosu henüz boş.")

    conn.close()


if __name__ == "__main__":
    sistem_raporu()