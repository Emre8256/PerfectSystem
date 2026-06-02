import os
import sys
import sqlite3
import time
import logging
from datetime import datetime, timezone

# -------------------------------------------------
# Proje kök dizinini ve veritabanı yolunu ayarla
# -------------------------------------------------
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_PATH = os.path.join(BASE_DIR, "database", "veri_tapinagi.db")
LOG_PATH = os.path.join(BASE_DIR, "guardian.log")

# -------------------------------------------------
# Tarama ayarları
# -------------------------------------------------
SCAN_INTERVAL = 5  # saniye (3-5 arası önerilir)
DB_TIMEOUT = 10    # veritabanı kilit bekleme süresi

# -------------------------------------------------
# Logging ayarları (hem dosyaya hem konsola)
# -------------------------------------------------
logger = logging.getLogger("Guardian")
logger.setLevel(logging.INFO)

# Dosya handler
file_handler = logging.FileHandler(LOG_PATH, encoding="utf-8")
file_handler.setLevel(logging.INFO)
file_handler.setFormatter(logging.Formatter("%(asctime)s - %(levelname)s - %(message)s"))

# Konsol handler
console_handler = logging.StreamHandler(sys.stdout)
console_handler.setLevel(logging.INFO)
console_handler.setFormatter(logging.Formatter("%(asctime)s - %(levelname)s - %(message)s"))

# Handler'ları ekle
logger.addHandler(file_handler)
logger.addHandler(console_handler)


def get_db_connection():
    """
    Veritabanına güvenli şekilde bağlanır.
    Timeout süresi ayarlanabilir, bu sayede kilitlenme azaltılır.
    """
    try:
        conn = sqlite3.connect(DB_PATH, timeout=DB_TIMEOUT)
        conn.execute("PRAGMA journal_mode=WAL")  # Write-Ahead Logging - eşzamanlı erişim için
        return conn
    except sqlite3.OperationalError as e:
        error_msg = f"Veritabanı bağlantı hatası (OperationalError): {e}"
        logger.error(error_msg)
        return None
    except sqlite3.Error as e:
        error_msg = f"Veritabanı bağlantı hatası: {e}"
        logger.error(error_msg)
        return None
    except Exception as e:
        error_msg = f"Beklenmeyen bağlantı hatası: {e}"
        logger.exception(error_msg)
        return None


# ---------- Yardımcı fonksiyonlar ----------
def contains_xss(text: str) -> bool:
    if not text:
        return False
    t = text.lower()
    patterns = ["<script", "</script", "<img", "onerror=", "<iframe", "<h1"]
    return any(p in t for p in patterns)


def contains_sql_injection(text: str) -> bool:
    if not text:
        return False
    t = text.lower()
    patterns = ["or '1'='1'", "or 1=1", "drop table", "select * from", "-- "]
    return any(p in t for p in patterns)


# ---------- KURAL KONTROLÜ ----------
def find_violations(member_row):
    """
    members tablosundan gelen tek bir satır için
    hangi kuralların ihlal edildiğini bulur.

    member_row:
      (id, uye_no, ad, soyad, email, telefon, adres, aciklama, created_at)
    """
    try:
        (
            member_id,
            uye_no,
            ad,
            soyad,
            email,
            telefon,
            adres,
            aciklama,
            created_at,
        ) = member_row

        reasons = []

        # Güvenli string dönüşümü
        try:
            uye_no_str = (uye_no or "").strip()
            ad_str = (ad or "").strip()
            soyad_str = (soyad or "").strip()
            email_str = (email or "").strip()
            telefon_str = (telefon or "").strip()
            adres_str = (adres or "").strip()
            aciklama_str = (aciklama or "").strip()
        except (TypeError, AttributeError) as e:
            logger.error(f"ID={member_id} için veri dönüşüm hatası: {e}")
            return ["Veri formatı bozuk - dönüşüm hatası"]

        # 1) Üyelik Numarası (uye_no) format kontrolü
        if len(uye_no_str) < 4 or len(uye_no_str) > 20:
            reasons.append("Üyelik numarası uzunluğu geçersiz (4-20 karakter olmalı)")
        if not any(ch.isalpha() for ch in uye_no_str) or not any(
            ch.isdigit() for ch in uye_no_str
        ):
            reasons.append("Üyelik numarası harf + rakam içermiyor")
        if contains_xss(uye_no_str) or contains_sql_injection(uye_no_str):
            reasons.append("Üyelik numarası zararlı içerik içeriyor (XSS/SQLi)")

        # 2) Ad kontrolü
        if len(ad_str) < 3:
            reasons.append("Ad 3 karakterden kısa")
        if any(ch.isdigit() for ch in ad_str):
            reasons.append("Ad rakam içeremez")
        if contains_xss(ad_str):
            reasons.append("Ad alanında XSS tespit edildi")

        # 3) Soyad kontrolü
        if len(soyad_str) < 2:
            reasons.append("Soyad 2 karakterden kısa")
        if any(ch.isdigit() for ch in soyad_str):
            reasons.append("Soyad rakam içeremez")
        if contains_xss(soyad_str):
            reasons.append("Soyad alanında XSS tespit edildi")

        # 4) Email formatı
        if "@" not in email_str or "." not in email_str.split("@")[-1]:
            reasons.append("Email formatı geçersiz")
        if contains_xss(email_str) or contains_sql_injection(email_str):
            reasons.append("Email alanında XSS/SQLi tespit edildi")

        # 5) Telefon numarası (NOT NULL, sadece rakam, 10–11 hane)
        digits_only = "".join(ch for ch in telefon_str if ch.isdigit())
        if len(digits_only) < 10 or len(digits_only) > 11:
            reasons.append("Telefon numarası uzunluğu geçersiz (10-11 hane olmalı)")
        if not digits_only.isdigit():
            reasons.append("Telefon numarası rakamlardan oluşmalı")

        # 6) Adres ve Açıklama alanında saldırı kontrolü
        combined_text = adres_str + " " + aciklama_str
        if contains_xss(combined_text):
            reasons.append("Adres/Açıklama alanında XSS tespit edildi")
        if contains_sql_injection(combined_text):
            reasons.append("Adres/Açıklama alanında SQL injection patterni tespit edildi")

        return reasons

    except (ValueError, IndexError) as e:
        logger.error(f"Kural kontrolü sırasında veri hatası: {e}, row={member_row}")
        return ["Veri formatı bozuk - parse hatası"]
    except Exception as e:
        logger.exception(f"Kural kontrolünde beklenmeyen hata: {e}")
        return ["Beklenmeyen hata - kural kontrolü yapılamadı"]


# ---------- KAYDI KARANTİNAYA ALMA ----------
def move_to_quarantine(conn, member_row, reasons):
    """
    Hatalı üyeyi quarantine_members tablosuna taşır ve members'tan siler.
    İşlem atomik olarak gerçekleştirilir (transaction).
    """
    try:
        (
            member_id,
            uye_no,
            ad,
            soyad,
            email,
            telefon,
            adres,
            aciklama,
            created_at,
        ) = member_row

        reason_text = "; ".join(reasons)
        quarantined_at = datetime.now(timezone.utc).isoformat(timespec="seconds")

        try:
            with conn:
                cursor = conn.cursor()
                
                # Zaten karantinada mı kontrol et
                cursor.execute(
                    "SELECT 1 FROM quarantine_members WHERE original_id = ?",
                    (member_id,)
                )
                if cursor.fetchone():
                    logger.info(f"Skip: original_id={member_id} zaten karantinada.")
                    return False

                # Karantinaya ekle
                cursor.execute(
                    """
                    INSERT INTO quarantine_members
                        (original_id, uye_no, ad, soyad, email, telefon, adres, aciklama, reason, quarantined_at)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        member_id,
                        uye_no,
                        ad,
                        soyad,
                        email,
                        telefon,
                        adres,
                        aciklama,
                        reason_text,
                        quarantined_at,
                    ),
                )

                # Members'tan sil
                cursor.execute("DELETE FROM members WHERE id = ?", (member_id,))

            log_msg = f"ID={member_id}, uye_no={uye_no} karantinaya alındı. Sebepler: {reason_text}"
            logger.warning(log_msg)
            return True

        except sqlite3.IntegrityError as e:
            logger.error(f"Karantina ekleme hatası (IntegrityError) ID={member_id}: {e}")
            return False
        except sqlite3.OperationalError as e:
            logger.error(f"Karantina işlemi sırasında veritabanı hatası ID={member_id}: {e}")
            return False

    except (ValueError, IndexError) as e:
        logger.error(f"Karantina işleminde veri parse hatası: {e}")
        return False
    except Exception as e:
        logger.exception(f"Karantina işleminde beklenmeyen hata: {e}")
        return False

# ---------- FULL SCAN ----------
def scan_members_once():
    """
    members tablosunu HER SEFERİNDE TAMAMEN tarar.
    Tüm işlemler try/except ile korunur.
    """
    conn = None
    start_time = time.time()
    
    try:
        conn = get_db_connection()
        if conn is None:
            logger.error("Veritabanı bağlantısı kurulamadı, tarama atlanıyor.")
            return

        cursor = conn.cursor()

        try:
            cursor.execute(
                """
                SELECT id, uye_no, ad, soyad, email, telefon, adres, aciklama, created_at
                FROM members;
                """
            )
            rows = cursor.fetchall()
        except sqlite3.OperationalError as e:
            logger.error(f"Üye listesi çekilemedi (OperationalError): {e}")
            return
        except sqlite3.Error as e:
            logger.error(f"Üye listesi sorgu hatası: {e}")
            return

        total = len(rows)
        moved = 0
        errors = 0

        for row in rows:
            try:
                reasons = find_violations(row)
                if reasons:
                    if move_to_quarantine(conn, row, reasons):
                        moved += 1
            except Exception as e:
                errors += 1
                member_id = row[0] if row else "?"
                logger.error(f"ID={member_id} işlenirken hata: {e}")
                continue  # Bir kayıt hata verse de diğerlerine devam et

        elapsed = time.time() - start_time
        
        info_msg = (
            f"Guardian tarama tamamlandı. "
            f"Toplam: {total} üye, Karantina: {moved}, Hata: {errors}, "
            f"Süre: {elapsed:.2f}s"
        )
        logger.info(info_msg)

    except sqlite3.Error as e:
        logger.error(f"Tarama sırasında veritabanı hatası: {e}")
    except Exception as e:
        logger.exception(f"Tarama sırasında beklenmeyen hata: {e}")
    finally:
        if conn:
            try:
                conn.close()
            except Exception as e:
                logger.error(f"Bağlantı kapatılırken hata: {e}")


# ---------- Sonsuz Döngü ----------
if __name__ == "__main__":
    print("=" * 60)
    print("🛡  Guardian (Clu) başlatıldı - Kütüphane Üyelik Sistemi")
    print("=" * 60)
    print(f"📌 Veritabanı: {DB_PATH}")
    print(f"📌 Log dosyası: {LOG_PATH}")
    print(f"📌 Tarama aralığı: {SCAN_INTERVAL} saniye")
    print(f"📌 DB timeout: {DB_TIMEOUT} saniye")
    print("-" * 60)
    print("Her taramada members tablosu tamamen kontrol edilecek...")
    print("Durdurmak için Ctrl+C\n")
    
    logger.info(f"Guardian başlatıldı. Tarama aralığı: {SCAN_INTERVAL}s, DB timeout: {DB_TIMEOUT}s")

    try:
        while True:
            try:
                scan_members_once()
            except KeyboardInterrupt:
                raise  # Üst seviyeye ilet
            except Exception as e:
                logger.exception(f"Ana döngüde beklenmeyen hata: {e}")
                # Hata olsa bile çalışmaya devam et
            
            time.sleep(SCAN_INTERVAL)
            
    except KeyboardInterrupt:
        print("\n")
        logger.info("Guardian kullanıcı tarafından durduruldu (Ctrl+C).")
        print("🛑 Guardian durduruldu.")
    except Exception as e:
        logger.exception(f"Guardian kritik hata ile sonlandı: {e}")
        print(f"❌ Kritik hata: {e}")
