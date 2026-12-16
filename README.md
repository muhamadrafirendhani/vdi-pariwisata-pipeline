# Dashboard Analitik Pariwisata Indonesia (Multi-DBMS Data Pipeline)

Proyek ini dibuat untuk memenuhi Tugas Mandiri Terstruktur Mata Kuliah **Visualisasi Data dan Informasi**.

* **Nama:** Muhammad Rafi Rendhani
* **NIM:** 220660121116
* **Live App URL:** https://vdi-pariwisata-pipeline-fga8p3pjx9cvqcbn9kgg3m.streamlit.app/

## Arsitektur Multi-DBMS
Aplikasi ini menggabungkan dua sistem basis data berbeda pada level aplikasi:
1. **DBMS 1 — Supabase (PostgreSQL Cloud):** Menyimpan data dinamis transaksi kunjungan dan ulasan wisatawan (`kunjungan_wisata`).
2. **DBMS 2 — SQLite (Local Embedded):** Menyimpan data master destinasi, kategori, harga tiket, dan koordinat geospasial (`destinasi_master`).

## Alur Data Pipeline
1. Aplikasi mengambil tabel `kunjungan_wisata` dari Supabase menggunakan `SQLAlchemy` + `psycopg2-binary` (kredensial dikelola via `st.secrets`).
2. Aplikasi mengambil tabel `destinasi_master` dari file `database/destinasi_local.db` menggunakan `sqlite3`.
3. Kedua DataFrame digabungkan (*data federation*) di memori menggunakan `pandas.merge()` pada kunci `destinasi_id`, lalu dihitung metrik estimasi pendapatannya.

## Fitur Interaktivitas
* Filter multi-select berdasarkan **Kategori Wisata** dan **Asal Wisatawan**.
* Peta interaktif geospasial (`Plotly Scatter Mapbox`) dengan hover detail rating & jumlah pengunjung.
* Grafik tren kunjungan bulanan dan perbandingan pendapatan per destinasi.
* Ekspor data hasil penggabungan ke format CSV.

## Sitasi & Referensi
* **Sumber Data Primer:** Adaptasi skema dari [Indonesia Tourism Destination - Kaggle](https://www.kaggle.com/datasets/aprabowo/indonesia-tourism-destination).
* **Referensi Kode & Konektivitas:** [Streamlit Official Docs - Connect to Supabase](https://docs.streamlit.io/develop/tutorials/databases/supabase) & [Plotly Python Documentation](https://plotly.com/python/).
