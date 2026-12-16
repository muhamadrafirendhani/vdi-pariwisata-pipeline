# app.py
import os
import sqlite3
import pandas as pd
import plotly.express as px
import streamlit as st
from sqlalchemy import create_engine

# --- KONFIGURASI HALAMAN ---
st.set_page_config(
    page_title="Pariwisata Analytics | Multi-DBMS Dashboard",
    page_icon="🏝️",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# --- CUSTOM CSS (MODERN SAAS / VERCEL LIGHT THEME) ---
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');

    html, body, [class*="css"] {
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
    }

    /* Background utama */
    .stApp {
        background-color: #F8FAFC;
    }

    /* Rapikan padding atas halaman */
    .block-container {
        padding-top: 1.5rem;
        padding-bottom: 2.5rem;
        max-width: 1400px;
    }

    /* Sembunyikan elemen bawaan Streamlit yang mengganggu */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    header {visibility: hidden;}

    /* Styling container card bawaan Streamlit */
    [data-testid="stVerticalBlockBorderWrapper"] {
        background-color: #FFFFFF;
        border: 1px solid #E2E8F0 !important;
        border-radius: 14px !important;
        padding: 1.25rem !important;
        box-shadow: 0 1px 3px rgba(15, 23, 42, 0.04), 0 1px 2px rgba(15, 23, 42, 0.02);
    }

    /* Top Header Bar */
    .top-header {
        display: flex;
        justify-content: space-between;
        align-items: center;
        background: #FFFFFF;
        border: 1px solid #E2E8F0;
        border-radius: 14px;
        padding: 1.1rem 1.5rem;
        margin-bottom: 1.25rem;
        box-shadow: 0 1px 3px rgba(15, 23, 42, 0.04);
    }
    .brand-group {
        display: flex;
        align-items: center;
        gap: 14px;
    }
    .brand-icon {
        width: 42px;
        height: 42px;
        border-radius: 10px;
        background: linear-gradient(135deg, #2563EB, #1D4ED8);
        color: white;
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 20px;
        box-shadow: 0 4px 10px rgba(37, 99, 235, 0.25);
    }
    .brand-title {
        font-size: 1.25rem;
        font-weight: 700;
        color: #0F172A;
        margin: 0;
        line-height: 1.2;
    }
    .brand-subtitle {
        font-size: 0.82rem;
        color: #64748B;
        margin: 2px 0 0 0;
    }
    .status-badge {
        display: inline-flex;
        align-items: center;
        gap: 6px;
        background-color: #ECFDF5;
        color: #059669;
        border: 1px solid #A7F3D0;
        padding: 6px 12px;
        border-radius: 999px;
        font-size: 0.78rem;
        font-weight: 600;
    }

    /* KPI Cards */
    .kpi-card {
        background: #FFFFFF;
        border: 1px solid #E2E8F0;
        border-radius: 14px;
        padding: 1.2rem 1.3rem;
        box-shadow: 0 1px 3px rgba(15, 23, 42, 0.04);
        transition: transform 0.15s ease, box-shadow 0.15s ease;
    }
    .kpi-card:hover {
        transform: translateY(-2px);
        box-shadow: 0 6px 16px rgba(15, 23, 42, 0.06);
    }
    .kpi-top {
        display: flex;
        justify-content: space-between;
        align-items: center;
        margin-bottom: 0.75rem;
    }
    .kpi-label {
        font-size: 0.75rem;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.04em;
        color: #64748B;
    }
    .kpi-icon {
        width: 34px;
        height: 34px;
        border-radius: 9px;
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 16px;
    }
    .kpi-value {
        font-size: 1.65rem;
        font-weight: 700;
        color: #0F172A;
        line-height: 1.2;
        margin-bottom: 0.45rem;
    }
    .kpi-sub {
        font-size: 0.78rem;
        color: #64748B;
        display: flex;
        align-items: center;
        gap: 6px;
    }
    .pill-green {
        background: #ECFDF5;
        color: #059669;
        padding: 2px 7px;
        border-radius: 6px;
        font-weight: 600;
        font-size: 0.73rem;
    }
    .pill-blue {
        background: #EFF6FF;
        color: #2563EB;
        padding: 2px 7px;
        border-radius: 6px;
        font-weight: 600;
        font-size: 0.73rem;
    }

    /* Section Titles inside Cards */
    .card-title {
        font-size: 1rem;
        font-weight: 700;
        color: #0F172A;
        margin-bottom: 2px;
    }
    .card-desc {
        font-size: 0.8rem;
        color: #64748B;
        margin-bottom: 0.85rem;
    }
</style>
""", unsafe_allow_html=True)

# --- 1. KONEKSI & EKSTRAKSI DATA (MULTI-DBMS PIPELINE) ---
@st.cache_data(ttl=300)
def load_supabase_data():
    """DBMS 1: Mengambil data transaksi kunjungan dari Supabase (PostgreSQL Cloud)."""
    db_url = st.secrets["SUPABASE_DB_URL"]
    engine = create_engine(db_url)
    query = "SELECT * FROM kunjungan_wisata;"
    return pd.read_sql(query, engine)

@st.cache_data(ttl=300)
def load_sqlite_data():
    """DBMS 2: Mengambil data master destinasi & geospasial dari SQLite lokal."""
    base_dir = os.path.dirname(os.path.abspath(__file__))
    db_dir = os.path.join(base_dir, "database")
    os.makedirs(db_dir, exist_ok=True)
    db_path = os.path.join(db_dir, "destinasi_local.db")

    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    # Auto-seed jika tabel belum terbaca di server cloud
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='destinasi_master';")
    if cursor.fetchone() is None:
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

    df_destinasi = pd.read_sql("SELECT * FROM destinasi_master;", conn)
    conn.close()
    return df_destinasi

def run_data_federation():
    """Data Federation / Joining di level aplikasi menggunakan Pandas."""
    df_kunjungan = load_supabase_data()
    df_destinasi = load_sqlite_data()

    df_merged = pd.merge(
        df_kunjungan,
        df_destinasi,
        on="destinasi_id",
        how="inner"
    )

    df_merged["tanggal_kunjungan"] = pd.to_datetime(df_merged["tanggal_kunjungan"])
    df_merged["bulan"] = df_merged["tanggal_kunjungan"].dt.to_period("M").astype(str)
    df_merged["estimasi_pendapatan"] = df_merged["jumlah_pengunjung"] * df_merged["harga_tiket"]
    return df_merged

try:
    df = run_data_federation()
except Exception as e:
    st.error(f"Gagal menghubungkan database: {e}")
    st.stop()

# --- 2. TOP HEADER BAR ---
st.markdown("""
<div class="top-header">
    <div class="brand-group">
        <div class="brand-icon">🏝️</div>
        <div>
            <div class="brand-title">Pariwisata Analytics</div>
            <div class="brand-subtitle">Executive Multi-DBMS Dashboard &bull; Supabase (PostgreSQL) + SQLite (Local)</div>
        </div>
    </div>
    <div class="status-badge">
        <span>●</span> Multi-DBMS Connected
    </div>
</div>
""", unsafe_allow_html=True)

# --- 3. HORIZONTAL FILTER BAR ---
with st.container(border=True):
    f1, f2, f3, f4 = st.columns([1.2, 1.2, 1.2, 1.2])
    with f1:
        kategori_opts = ["Semua Kategori"] + sorted(df["kategori"].unique().tolist())
        sel_kategori = st.selectbox("Kategori Wisata", kategori_opts)
    with f2:
        provinsi_opts = ["Semua Provinsi"] + sorted(df["provinsi"].unique().tolist())
        sel_provinsi = st.selectbox("Provinsi", provinsi_opts)
    with f3:
        asal_opts = ["Semua Wisatawan"] + sorted(df["asal_wisatawan"].unique().tolist())
        sel_asal = st.selectbox("Asal Wisatawan", asal_opts)
    with f4:
        bulan_opts = ["Semua Bulan"] + sorted(df["bulan"].unique().tolist())
        sel_bulan = st.selectbox("Periode Bulan", bulan_opts)

# Terapkan Filter
df_filtered = df.copy()
if sel_kategori != "Semua Kategori":
    df_filtered = df_filtered[df_filtered["kategori"] == sel_kategori]
if sel_provinsi != "Semua Provinsi":
    df_filtered = df_filtered[df_filtered["provinsi"] == sel_provinsi]
if sel_asal != "Semua Wisatawan":
    df_filtered = df_filtered[df_filtered["asal_wisatawan"] == sel_asal]
if sel_bulan != "Semua Bulan":
    df_filtered = df_filtered[df_filtered["bulan"] == sel_bulan]

if df_filtered.empty:
    st.warning("Tidak ada data yang sesuai dengan kombinasi filter yang dipilih.")
    st.stop()

# --- 4. KPI METRIC CARDS (4 KOLOM) ---
total_pendapatan = df_filtered["estimasi_pendapatan"].sum()
total_pengunjung = int(df_filtered["jumlah_pengunjung"].sum())
avg_rating = df_filtered["rating"].mean()
jumlah_destinasi = df_filtered["nama_destinasi"].nunique()

def format_rupiah_short(val):
    if val >= 1_000_000_000:
        return f"Rp {val/1_000_000_000:,.2f} M"
    elif val >= 1_000_000:
        return f"Rp {val/1_000_000:,.1f} Jt"
    return f"Rp {val:,.0f}"

top_dest = df_filtered.groupby("nama_destinasi")["jumlah_pengunjung"].sum().idxmax()
domestik_pct = (
    df_filtered[df_filtered["asal_wisatawan"] == "Domestik"]["jumlah_pengunjung"].sum()
    / total_pengunjung * 100
) if total_pengunjung > 0 else 0

k1, k2, k3, k4 = st.columns(4)

with k1:
    st.markdown(f"""
    <div class="kpi-card">
        <div class="kpi-top">
            <span class="kpi-label">Estimasi Pendapatan</span>
            <div class="kpi-icon" style="background:#EFF6FF; color:#2563EB;">💰</div>
        </div>
        <div class="kpi-value">{format_rupiah_short(total_pendapatan)}</div>
        <div class="kpi-sub"><span class="pill-green">Tiket Masuk</span> Total dari {len(df_filtered)} transaksi</div>
    </div>
    """, unsafe_allow_html=True)

with k2:
    st.markdown(f"""
    <div class="kpi-card">
        <div class="kpi-top">
            <span class="kpi-label">Total Pengunjung</span>
            <div class="kpi-icon" style="background:#ECFDF5; color:#059669;">👥</div>
        </div>
        <div class="kpi-value">{total_pengunjung:,}</div>
        <div class="kpi-sub"><span class="pill-blue">{domestik_pct:.0f}% Domestik</span> Wisatawan tercatat</div>
    </div>
    """, unsafe_allow_html=True)

with k3:
    st.markdown(f"""
    <div class="kpi-card">
        <div class="kpi-top">
            <span class="kpi-label">Rata-rata Rating</span>
            <div class="kpi-icon" style="background:#FFFBEB; color:#D97706;">⭐</div>
        </div>
        <div class="kpi-value">{avg_rating:.2f} <span style="font-size:0.95rem; color:#94A3B8; font-weight:500;">/ 5.0</span></div>
        <div class="kpi-sub"><span class="pill-green">Sangat Baik</span> Kepuasan pengunjung</div>
    </div>
    """, unsafe_allow_html=True)

with k4:
    st.markdown(f"""
    <div class="kpi-card">
        <div class="kpi-top">
            <span class="kpi-label">Destinasi Terpopuler</span>
            <div class="kpi-icon" style="background:#F5F3FF; color:#7C3AED;">📍</div>
        </div>
        <div class="kpi-value" style="font-size:1.35rem; padding-top:4px; padding-bottom:4px;">{top_dest}</div>
        <div class="kpi-sub"><span class="pill-blue">{jumlah_destinasi} Lokasi</span> Aktif pada filter ini</div>
    </div>
    """, unsafe_allow_html=True)

st.markdown("<div style='height: 16px;'></div>", unsafe_allow_html=True)

# Palet Warna Modern Corporate
PALETTE = ["#2563EB", "#10B981", "#F59E0B", "#8B5CF6", "#06B6D4", "#EC4899"]

# --- 5. ROW 1 CHARTS: TREN BULANAN & DONUT KATEGORI ---
col_left, col_right = st.columns([1.65, 1])

with col_left:
    with st.container(border=True):
        st.markdown('<div class="card-title">Tren Kunjungan Bulanan</div>', unsafe_allow_html=True)
        st.markdown('<div class="card-desc">Perbandingan volume kunjungan Domestik vs Mancanegara dari waktu ke waktu</div>', unsafe_allow_html=True)

        df_trend = df_filtered.groupby(["bulan", "asal_wisatawan"], as_index=False)["jumlah_pengunjung"].sum()
        fig_trend = px.area(
            df_trend,
            x="bulan",
            y="jumlah_pengunjung",
            color="asal_wisatawan",
            markers=True,
            color_discrete_map={"Domestik": "#2563EB", "Mancanegara": "#10B981"},
            labels={"bulan": "", "jumlah_pengunjung": "Pengunjung", "asal_wisatawan": "Asal"}
        )
        fig_trend.update_traces(line=dict(width=2.5, shape="spline"), marker=dict(size=7))
        fig_trend.update_layout(
            height=340,
            margin=dict(l=10, r=10, t=10, b=10),
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1, title=None),
            xaxis=dict(showgrid=False, linecolor="#E2E8F0"),
            yaxis=dict(showgrid=True, gridcolor="#F1F5F9", zeroline=False),
            hovermode="x unified"
        )
        st.plotly_chart(fig_trend, use_container_width=True)

with col_right:
    with st.container(border=True):
        st.markdown('<div class="card-title">Komposisi Kategori Wisata</div>', unsafe_allow_html=True)
        st.markdown('<div class="card-desc">Proporsi total pengunjung berdasarkan segmen kategori</div>', unsafe_allow_html=True)

        df_kat = df_filtered.groupby("kategori", as_index=False)["jumlah_pengunjung"].sum()
        fig_donut = px.pie(
            df_kat,
            names="kategori",
            values="jumlah_pengunjung",
            hole=0.62,
            color_discrete_sequence=PALETTE
        )
        fig_donut.update_traces(
            textposition="inside",
            textinfo="percent",
            hovertemplate="<b>%{label}</b><br>Pengunjung: %{value:,}<br>Porsi: %{percent}<extra></extra>"
        )
        fig_donut.update_layout(
            height=340,
            margin=dict(l=10, r=10, t=10, b=10),
            paper_bgcolor="rgba(0,0,0,0)",
            legend=dict(orientation="h", yanchor="top", y=-0.05, xanchor="center", x=0.5),
            annotations=[dict(
                text=f"<b>{total_pengunjung:,}</b><br><span style='font-size:11px;color:#64748B;'>Total</span>",
                x=0.5, y=0.5, font_size=15, showarrow=False
            )]
        )
        st.plotly_chart(fig_donut, use_container_width=True)

st.markdown("<div style='height: 16px;'></div>", unsafe_allow_html=True)

# --- 6. ROW 2 CHARTS: PENDAPATAN PER DESTINASI & PETA GEOSPASIAL ---
col_bar, col_map = st.columns([1, 1.15])

with col_bar:
    with st.container(border=True):
        st.markdown('<div class="card-title">Performa Pendapatan per Destinasi</div>', unsafe_allow_html=True)
        st.markdown('<div class="card-desc">Estimasi omzet tiket hasil federasi harga (SQLite) & kunjungan (Supabase)</div>', unsafe_allow_html=True)

        df_rev = df_filtered.groupby(["nama_destinasi", "kategori"], as_index=False)["estimasi_pendapatan"].sum()
        df_rev = df_rev.sort_values("estimasi_pendapatan", ascending=True)
        df_rev["label_rp"] = df_rev["estimasi_pendapatan"].apply(format_rupiah_short)

        fig_bar = px.bar(
            df_rev,
            x="estimasi_pendapatan",
            y="nama_destinasi",
            color="kategori",
            orientation="h",
            text="label_rp",
            color_discrete_sequence=PALETTE,
            labels={"estimasi_pendapatan": "Estimasi Pendapatan (Rp)", "nama_destinasi": "", "kategori": "Kategori"}
        )
        fig_bar.update_traces(textposition="outside", cliponaxis=False)
        fig_bar.update_layout(
            height=360,
            margin=dict(l=10, r=50, t=10, b=10),
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1, title=None),
            xaxis=dict(showgrid=True, gridcolor="#F1F5F9", showticklabels=False, title=None),
            yaxis=dict(showgrid=False)
        )
        st.plotly_chart(fig_bar, use_container_width=True)

with col_map:
    with st.container(border=True):
        st.markdown('<div class="card-title">Sebaran Geospasial Destinasi</div>', unsafe_allow_html=True)
        st.markdown('<div class="card-desc">Ukuran lingkaran merepresentasikan total volume kunjungan per titik lokasi</div>', unsafe_allow_html=True)

        df_map = df_filtered.groupby(
            ["nama_destinasi", "provinsi", "kategori", "latitude", "longitude"], as_index=False
        ).agg(
            total_pengunjung=("jumlah_pengunjung", "sum"),
            rata_rating=("rating", "mean")
        )
        fig_map = px.scatter_map(
            df_map,
            lat="latitude",
            lon="longitude",
            size="total_pengunjung",
            color="kategori",
            color_discrete_sequence=PALETTE,
            hover_name="nama_destinasi",
            hover_data={
                "provinsi": True,
                "total_pengunjung": ":,",
                "rata_rating": ":.2f",
                "latitude": False,
                "longitude": False
            },
            zoom=3.7,
            center={"lat": -2.5, "lon": 118.0},
            map_style="carto-positron",
            height=360
        )
        fig_map.update_layout(
            margin=dict(r=0, t=0, l=0, b=0),
            legend=dict(orientation="h", yanchor="top", y=0.99, xanchor="left", x=0.01, bgcolor="rgba(255,255,255,0.85)")
        )
        st.plotly_chart(fig_map, use_container_width=True)

st.markdown("<div style='height: 16px;'></div>", unsafe_allow_html=True)

# --- 7. ROW 3: DATA TABLE TERFEDERASI ---
with st.container(border=True):
    t_head1, t_head2 = st.columns([3, 1])
    with t_head1:
        st.markdown('<div class="card-title">Data Gabungan Multi-DBMS (Supabase + SQLite)</div>', unsafe_allow_html=True)
        st.markdown('<div class="card-desc">Hasil operasi <code>pandas.merge()</code> berdasarkan <code>destinasi_id</code></div>', unsafe_allow_html=True)
    with t_head2:
        csv = df_filtered.to_csv(index=False).encode("utf-8")
        st.download_button(
            "⬇️ Ekspor CSV",
            data=csv,
            file_name="pariwisata_multi_dbms.csv",
            mime="text/csv",
            use_container_width=True
        )

    df_display = df_filtered[[
        "tanggal_kunjungan", "nama_destinasi", "provinsi", "kategori",
        "asal_wisatawan", "jumlah_pengunjung", "harga_tiket", "estimasi_pendapatan", "rating"
    ]].sort_values("tanggal_kunjungan", ascending=False)

    st.dataframe(
        df_display,
        use_container_width=True,
        hide_index=True,
        column_config={
            "tanggal_kunjungan": st.column_config.DateColumn("Tanggal", format="DD MMM YYYY"),
            "nama_destinasi": "Destinasi",
            "provinsi": "Provinsi",
            "kategori": "Kategori",
            "asal_wisatawan": "Asal",
            "jumlah_pengunjung": st.column_config.NumberColumn("Pengunjung", format="%d"),
            "harga_tiket": st.column_config.NumberColumn("Harga Tiket", format="Rp %d"),
            "estimasi_pendapatan": st.column_config.NumberColumn("Est. Pendapatan", format="Rp %d"),
            "rating": st.column_config.ProgressColumn("Rating", min_value=0, max_value=5, format="%.1f ⭐"),
        }
    )
