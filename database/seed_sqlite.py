# database/seed_sqlite.py
import sqlite3
import os

DB_PATH = os.path.join(os.path.dirname(__file__), "destinasi_local.db")

def init_sqlite():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS destinasi_master (
            destinasi_id INTEGER PRIMARY KEY,
            nama_destinasi TEXT NOT NULL,
            provinsi TEXT NOT NULL,
            kategori TEXT NOT NULL,
            harga_tiket INTEGER NOT NULL,
            latitude REAL NOT NULL,
            longitude REAL NOT NULL
        )
    """)

    # Bersihkan data lama agar aman jika dijalankan ulang
    cursor.execute("DELETE FROM destinasi_master")

    data_destinasi = [
        (1, "Candi Borobudur", "Jawa Tengah", "Budaya", 50000, -7.6079, 110.2038),
        (2, "Pantai Kuta", "Bali", "Bahari", 15000, -8.7185, 115.1686),
        (3, "Kawah Putih", "Jawa Barat", "Alam", 30000, -7.1662, 107.4021),
        (4, "Gunung Bromo", "Jawa Timur", "Alam", 35000, -7.9425, 112.9530),
        (5, "Raja Ampat", "Papua Barat Daya", "Bahari", 150000, -0.2346, 130.5079),
        (6, "Taman Mini Indonesia Indah", "DKI Jakarta", "Budaya", 25000, -6.3024, 106.8952),
        (7, "Danau Toba", "Sumatera Utara", "Alam", 20000, 2.6845, 98.8756),
        (8, "Malioboro", "DI Yogyakarta", "Kuliner & Belanja", 10000, -7.7926, 110.3658),
    ]

    cursor.executemany("""
        INSERT INTO destinasi_master 
        (destinasi_id, nama_destinasi, provinsi, kategori, harga_tiket, latitude, longitude)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """, data_destinasi)

    conn.commit()
    conn.close()
    print(f"Database SQLite berhasil dibuat di: {DB_PATH}")

if __name__ == "__main__":
    init_sqlite()