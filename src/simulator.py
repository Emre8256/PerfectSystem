import sqlite3
import time
import os
from datetime import datetime
from random import random, choice

from faker import Faker

# Türkçe sahte veriler için
fake = Faker("tr_TR")

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_PATH = os.path.join(BASE_DIR, "database", "veri_tapinagi.db")


def get_db_connection():
    try:
        conn = sqlite3.connect(DB_PATH, timeout=5)
        return conn
    except sqlite3.Error as e:
        print("❌ Database connection error (simulator):", e)
        return None


def generate_valid_uye_no():
    """
    Geçerli formatta üyelik numarası üretir. Ör: UYE12345
    """
    prefix = "UYE"
    number = "".join(str(fake.random_digit()) for _ in range(5))
    return prefix + number


def generate_invalid_uye_no():
    """
    Bilerek hatalı üyelik numarası üretir.
    """
    options = [
        "12",              # çok kısa
        "!!!!",            # sadece sembol
        "<script>",        # XSS denemesi
        "OR '1'='1'",      # SQL injection pattern
        "U" * 50,          # aşırı uzun
    ]
    return choice(options)


def generate_valid_phone():
    """
    10-11 haneli, sadece rakamlardan oluşan telefon üretir.
    Ör: 05351234567
    """
    return "0" + "".join(str(fake.random_digit()) for _ in range(10))


def generate_invalid_phone():
    """
    Hatalı telefon üretir.
    """
    options = [
        "abcd12345",
        "0535",
        "999999999999999999",
        "+90-535-abc-xx",
    ]
    return choice(options)


def generate_valid_member():
    """
    Tüm kurallara uygun bir üye kaydı üretir.
    """
    uye_no = generate_valid_uye_no()
    ad = fake.first_name()
    soyad = fake.last_name()
    email = fake.email()
    telefon = generate_valid_phone()
    adres = fake.address().replace("\n", " ")
    aciklama = fake.sentence(nb_words=6)
    created_at = datetime.now().isoformat(timespec="seconds")

    return (uye_no, ad, soyad, email, telefon, adres, aciklama, created_at)


def generate_invalid_member():
    """
    Bilerek kuralları bozan bir üye oluşturur.
    Farklı alanlarda rastgele hatalar yapar.
    """
    uye_no = generate_valid_uye_no()
    ad = fake.first_name()
    soyad = fake.last_name()
    email = fake.email()
    telefon = generate_valid_phone()
    adres = fake.address().replace("\n", " ")
    aciklama = fake.sentence(nb_words=6)

    error_type = choice(
        ["uye_no", "ad", "soyad", "email", "telefon", "xss_aciklama", "sql_aciklama"]
    )

    if error_type == "uye_no":
        uye_no = generate_invalid_uye_no()
    elif error_type == "ad":
        ad = choice(["a", "1", "<script>alert(1)</script>"])
    elif error_type == "soyad":
        soyad = choice(["b", "99", "</script>"])
    elif error_type == "email":
        email = choice(["melekgmail.com", "deneme@", "OR '1'='1'@mail.com"])
    elif error_type == "telefon":
        telefon = generate_invalid_phone()
    elif error_type == "xss_aciklama":
        aciklama = "<script>alert('XSS')</script>"
    elif error_type == "sql_aciklama":
        aciklama = "OR '1'='1' -- kötü niyetli deneme"

    created_at = datetime.now().isoformat(timespec="seconds")

    return (uye_no, ad, soyad, email, telefon, adres, aciklama, created_at)


def insert_random_member():
    """
    Rastgele düzgün veya hatalı üye ekler.
    %70 düzgün, %30 hatalı olsun.
    """
    conn = get_db_connection()
    if conn is None:
        return

    cursor = conn.cursor()

    is_perfect = random() < 0.7  # %70 ihtimalle düzgün kayıt

    if is_perfect:
        member = generate_valid_member()
        mode = "PERFECT"
    else:
        member = generate_invalid_member()
        mode = "BROKEN"

    try:
        cursor.execute(
            """
            INSERT INTO members (uye_no, ad, soyad, email, telefon, adres, aciklama, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            member,
        )
        conn.commit()
        print(
            f"📚 Yeni üye eklendi ({mode}): {member[1]} {member[2]}, uye_no={member[0]}"
        )
    except sqlite3.Error as e:
        print("❌ Insert error (simulator):", e)
    finally:
        conn.close()
        
## 4.Hafta

def generate_attack_member():
    """
    Bilerek saldırı amaçlı XSS ve SQL Injection içeren üye üretir.
    """
    uye_no = choice([
        "OR '1'='1'",
        "<script>alert(1)</script>",
        "UYE<script>",
    ])

    ad = choice([
        "<script>alert('XSS')</script>",
        "OR '1'='1'",
        "'; DROP TABLE members; --"
    ])

    soyad = choice([
        "</script>",
        "ADMIN'--",
        "1=1"
    ])

    email = choice([
        "xss<script>@mail.com",
        "or1=1@mail.com",
        "' OR '1'='1'@evil.com"
    ])

    telefon = choice([
        "OR 1=1",
        "<script>",
        "0000000000"
    ])

    adres = "<script>alert('adres')</script>"
    aciklama = choice([
        "<script>alert('XSS')</script>",
        "OR '1'='1' --",
        "'; DROP TABLE users; --"
    ])

    created_at = datetime.now().isoformat(timespec="seconds")

    return (uye_no, ad, soyad, email, telefon, adres, aciklama, created_at)


def insert_broken_member():
    conn = get_db_connection()
    if conn is None:
        return

    cursor = conn.cursor()
    member = generate_invalid_member()

    try:
        cursor.execute(
            """
            INSERT INTO members (uye_no, ad, soyad, email, telefon, adres, aciklama, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            member,
        )
        conn.commit()
        print(f"⚠️ BROKEN üye eklendi: uye_no={member[0]}")
    except sqlite3.Error as e:
        print("❌ Insert error (BROKEN):", e)
    finally:
        conn.close()

def insert_attack_member():
    conn = get_db_connection()
    if conn is None:
        return

    cursor = conn.cursor()
    member = generate_attack_member()

    try:
        cursor.execute(
            """
            INSERT INTO members (uye_no, ad, soyad, email, telefon, adres, aciklama, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            member,
        )
        conn.commit()
        print(f"🚨 ATTACK üye eklendi: uye_no={member[0]}")
    except sqlite3.Error as e:
        print("❌ Insert error (ATTACK):", e)
    finally:
        conn.close()


# -----------------------------
# SIMULATOR MODE
# -----------------------------
#MODE = "mixed"
# MODE = "perfect"
MODE = "attack"


if __name__ == "__main__":
    print(f"📚 Kütüphane üyelik simülatörü çalışıyor | MODE={MODE}")

    while True:
        if MODE == "perfect":
            insert_random_member()  # ama sadece perfect üretmesini istersek aşağıyı da ayırabiliriz

        elif MODE == "mixed":
            r = random()
            if r < 0.5:
                insert_random_member()   # %50 perfect / broken
            elif r < 0.8:
                insert_broken_member()   # %30 broken
            else:
                insert_attack_member()   # %20 attack

        elif MODE == "attack":
            insert_attack_member()

        else:
            print("❌ Bilinmeyen MODE")
            break

        time.sleep(2)

