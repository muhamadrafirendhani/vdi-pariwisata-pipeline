-- database/supabase_schema.sql
-- Tabel Transaksi Kunjungan & Ulasan Wisatawan di Supabase (PostgreSQL)

CREATE TABLE IF NOT EXISTS kunjungan_wisata (
    kunjungan_id SERIAL PRIMARY KEY,
    destinasi_id INT NOT NULL,
    tanggal_kunjungan DATE NOT NULL,
    jumlah_pengunjung INT NOT NULL,
    rating DECIMAL(2,1) CHECK (rating >= 1.0 AND rating <= 5.0),
    asal_wisatawan VARCHAR(50)
);

-- Seed Data Kunjungan (Simulasi Transaksi 2025-2026)
INSERT INTO kunjungan_wisata (destinasi_id, tanggal_kunjungan, jumlah_pengunjung, rating, asal_wisatawan) VALUES
(1, '2025-01-15', 1200, 4.8, 'Domestik'),
(1, '2025-02-20', 950, 4.7, 'Mancanegara'),
(1, '2025-03-10', 1450, 4.9, 'Domestik'),
(2, '2025-01-18', 2100, 4.9, 'Mancanegara'),
(2, '2025-02-14', 1850, 4.8, 'Mancanegara'),
(2, '2025-03-22', 2300, 4.7, 'Domestik'),
(3, '2025-01-25', 800, 4.6, 'Domestik'),
(3, '2025-02-28', 1100, 4.8, 'Domestik'),
(3, '2025-03-15', 920, 4.5, 'Mancanegara'),
(4, '2025-01-12', 1600, 4.7, 'Domestik'),
(4, '2025-02-19', 1400, 4.6, 'Domestik'),
(4, '2025-03-28', 1750, 4.8, 'Mancanegara'),
(5, '2025-01-05', 650, 4.9, 'Mancanegara'),
(5, '2025-02-11', 720, 5.0, 'Mancanegara'),
(5, '2025-03-19', 890, 4.8, 'Domestik'),
(6, '2025-01-20', 1350, 4.5, 'Domestik'),
(6, '2025-02-25', 1250, 4.6, 'Domestik'),
(6, '2025-03-30', 1500, 4.7, 'Domestik'),
(7, '2025-01-10', 980, 4.7, 'Mancanegara'),
(7, '2025-02-16', 1120, 4.8, 'Domestik'),
(7, '2025-03-21', 1050, 4.6, 'Mancanegara'),
(8, '2025-01-29', 760, 4.4, 'Domestik'),
(8, '2025-02-18', 840, 4.5, 'Domestik'),
(8, '2025-03-25', 910, 4.6, 'Domestik');