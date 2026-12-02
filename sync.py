import streamlit as st
import pandas as pd
import psycopg2
import plotly.express as px

# =========================================================
# SIMONICA-SU | Antarmuka Modern Professional
# Catatan: file ini hanya mengatur aplikasi Streamlit.
# ETL, workflow GitHub Actions, Secrets, dan database Neon
# tidak diubah oleh kode ini.
# =========================================================

st.set_page_config(
    page_title="SIMONICA-SU | Monitoring Cabai Sumatera Utara",
    page_icon="🌶️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ------------------------- THEME -------------------------
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&display=swap');

:root {
    --green-950: #102d25;
    --green-900: #163d32;
    --green-800: #1d5142;
    --green-700: #26745a;
    --green-100: #e8f3ed;
    --red-600: #c94b4b;
    --ink: #172b25;
    --muted: #718078;
    --canvas: #f4f7f5;
    --line: #e4ebe6;
}

html, body, [class*="css"] {
    font-family: 'DM Sans', sans-serif;
}
.stApp {
    background: var(--canvas);
}
[data-testid="stHeader"] {
    background: rgba(244,247,245,0.92);
}
.block-container {
    padding-top: 1.6rem;
    padding-bottom: 2.5rem;
    max-width: 1500px;
}
section[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #102d25 0%, #163d32 100%);
    border-right: 1px solid #234b3e;
}
section[data-testid="stSidebar"] * {
    color: #edf5f0 !important;
}
section[data-testid="stSidebar"] [data-baseweb="select"] > div,
section[data-testid="stSidebar"] [data-baseweb="tag"] {
    background: #245443 !important;
    border-color: #3c6b59 !important;
}
section[data-testid="stSidebar"] [data-testid="stMultiSelect"] svg {
    fill: #edf5f0 !important;
}
section[data-testid="stSidebar"] hr {
    border-color: #426657;
}
section[data-testid="stSidebar"] .stRadio label {
    padding: 0.35rem 0;
}
section[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p {
    color: #d6e6dd;
}
.brand-mark {
    display: flex;
    align-items: center;
    gap: 12px;
    margin-bottom: 1.3rem;
}
.brand-icon {
    width: 46px;
    height: 46px;
    display: flex;
    align-items: center;
    justify-content: center;
    border-radius: 14px;
    background: #e8f3ed;
    font-size: 25px;
}
.brand-name {
    font-size: 1.15rem;
    font-weight: 800;
    letter-spacing: .04em;
    color: #ffffff;
}
.brand-sub {
    color: #b9d2c5;
    font-size: .72rem;
    margin-top: 2px;
}
.hero {
    background: linear-gradient(115deg, #163d32 0%, #26745a 72%, #3b8b68 100%);
    padding: 1.65rem 1.8rem;
    border-radius: 20px;
    color: white;
    margin-bottom: 1.25rem;
    box-shadow: 0 10px 28px rgba(16,45,37,.12);
}
.hero-kicker {
    color: #cce5d7;
    text-transform: uppercase;
    letter-spacing: .12em;
    font-size: .72rem;
    font-weight: 700;
}
.hero h1 {
    color: white;
    font-size: 2rem;
    line-height: 1.2;
    margin: .45rem 0 .5rem 0;
    font-weight: 800;
}
.hero p {
    color: #e1eee7;
    margin: 0;
    font-size: .94rem;
}
.section-title {
    color: var(--ink);
    font-size: 1.18rem;
    font-weight: 800;
    margin: .4rem 0 .2rem 0;
}
.section-caption {
    color: var(--muted);
    font-size: .83rem;
    margin-bottom: .9rem;
}
div[data-testid="stMetric"] {
    background: #ffffff;
    border: 1px solid var(--line);
    border-radius: 16px;
    padding: 17px 18px;
    box-shadow: 0 4px 14px rgba(24,55,43,.035);
}
div[data-testid="stMetricLabel"] {
    color: #64766c;
    font-weight: 600;
}
div[data-testid="stMetricValue"] {
    color: var(--green-900);
    font-weight: 800;
}
div[data-testid="stMetricDelta"] {
    font-size: .75rem;
}
div[data-testid="stPlotlyChart"] {
    background: #ffffff;
    border: 1px solid var(--line);
    border-radius: 16px;
    padding: 8px;
}
div[data-testid="stDataFrame"] {
    border: 1px solid var(--line);
    border-radius: 14px;
    overflow: hidden;
}
.stButton button, .stDownloadButton button {
    border-radius: 10px;
    font-weight: 700;
}
.stButton button[kind="primary"] {
    background: var(--green-800);
    border-color: var(--green-800);
}
div[data-testid="stAlert"] {
    border-radius: 12px;
}
footer {visibility: hidden;}
#MainMenu {visibility: hidden;}
</style>
""", unsafe_allow_html=True)

# ---------------------- DB CONNECTION --------------------
def get_database_url():
    try:
        return st.secrets["datacabaisumut"]["url"]
    except (KeyError, TypeError):
        st.error(
            "Konfigurasi database tidak ditemukan. "
            "Periksa Streamlit Secrets dengan key datacabaisumut.url."
        )
        st.stop()


def read_data(query, params=None):
    conn = None
    try:
        conn = psycopg2.connect(
            get_database_url(),
            connect_timeout=20,
            sslmode="require",
            application_name="SIMONICA_SU"
        )
        with conn.cursor() as cur:
            cur.execute(query, params)
            columns = [description[0] for description in cur.description]
            rows = cur.fetchall()
        return pd.DataFrame(rows, columns=columns)
    except psycopg2.Error as exc:
        st.error(f"Koneksi atau query database gagal: {type(exc).__name__}: {exc}")
        raise
    finally:
        if conn is not None:
            conn.close()


@st.cache_data(ttl=300, show_spinner="Mengambil data terbaru dari Neon...")
def load_data():
    query = """
        SELECT
            kode_cabai,
            tahun,
            kabupaten,
            komoditas,
            produksi_kw,
            harga_produsen_per_kg,
            harga_konsumen_per_kg
        FROM public.cabai_pusat
        ORDER BY tahun, kabupaten, komoditas
    """
    return read_data(query)


# ---------------------- MAP LOCATIONS --------------------
# Titik perkiraan pusat kabupaten/kota (ibu kota wilayah),
# digunakan untuk visualisasi lokasi, bukan batas administrasi.
# Wilayah tanpa titik yang cocok tetap tampil pada tabel dan grafik.
LOKASI_SUMUT = {
    "Asahan": (2.98, 99.62),
    "Batu Bara": (3.17, 99.50),
    "Dairi": (2.74, 98.32),
    "Deli Serdang": (3.56, 98.87),
    "Humbang Hasundutan": (2.26, 98.73),
    "Karo": (3.10, 98.49),
    "Labuhanbatu": (2.10, 99.83),
    "Labuhanbatu Selatan": (1.90, 100.10),
    "Labuhanbatu Utara": (2.58, 99.63),
    "Langkat": (3.76, 98.45),
    "Mandailing Natal": (0.86, 99.56),
    "Nias": (1.28, 97.61),
    "Nias Barat": (0.87, 97.53),
    "Nias Selatan": (0.57, 97.80),
    "Nias Utara": (1.32, 97.55),
    "Padang Lawas": (1.45, 99.98),
    "Padang Lawas Utara": (1.42, 99.62),
    "Pakpak Bharat": (2.56, 98.32),
    "Samosir": (2.64, 98.70),
    "Serdang Bedagai": (3.49, 99.15),
    "Simalungun": (2.96, 99.05),
    "Tapanuli Selatan": (1.55, 99.27),
    "Tapanuli Tengah": (1.69, 98.83),
    "Tapanuli Utara": (2.02, 98.97),
    "Toba": (2.33, 99.07),
    "Kota Medan": (3.59, 98.67),
    "Medan": (3.59, 98.67),
    "Kota Binjai": (3.60, 98.48),
    "Binjai": (3.60, 98.48),
    "Kota Sibolga": (1.74, 98.78),
    "Sibolga": (1.74, 98.78),
    "Kota Tanjungbalai": (2.97, 99.80),
    "Tanjungbalai": (2.97, 99.80),
    "Kota Pematangsiantar": (2.96, 99.06),
    "Pematangsiantar": (2.96, 99.06),
    "Kota Tebing Tinggi": (3.33, 99.16),
    "Tebing Tinggi": (3.33, 99.16),
    "Kota Padangsidimpuan": (1.38, 99.27),
    "Padangsidimpuan": (1.38, 99.27),
    "Kota Gunungsitoli": (1.28, 97.61),
    "Gunungsitoli": (1.28, 97.61),
}


# ------------------------- SIDEBAR -----------------------
with st.sidebar:
    st.markdown("""
    <div class="brand-mark">
        <div class="brand-icon">🌶️</div>
        <div>
            <div class="brand-name">SIMONICA-SU</div>
            <div class="brand-sub">Sistem Monitoring Cabai Sumatera Utara</div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("---")
    st.markdown("**FILTER DATA**")
    st.caption("Pilih cakupan data yang ingin dianalisis.")

# ------------------------- LOAD DATA ---------------------
try:
    df = load_data()
except Exception:
    st.error("Data belum dapat dimuat. Silakan periksa koneksi database.")
    st.stop()

if df.empty:
    st.warning("Belum terdapat data pada database pusat.")
    st.stop()

numeric_columns = [
    "produksi_kw",
    "harga_produsen_per_kg",
    "harga_konsumen_per_kg"
]
for column in numeric_columns:
    df[column] = pd.to_numeric(df[column], errors="coerce")

df["tahun"] = pd.to_numeric(df["tahun"], errors="coerce")
df["kabupaten"] = df["kabupaten"].astype(str).str.strip()
df["komoditas"] = df["komoditas"].astype(str).str.strip()

with st.sidebar:
    years = sorted(df["tahun"].dropna().unique().tolist())
    districts = sorted(df["kabupaten"].dropna().unique().tolist())
    commodities = sorted(df["komoditas"].dropna().unique().tolist())

    selected_years = st.multiselect(
        "Tahun",
        years,
        default=years,
        format_func=lambda value: str(int(value))
    )
    selected_districts = st.multiselect(
        "Kabupaten/Kota",
        districts,
        default=districts
    )
    selected_commodities = st.multiselect(
        "Komoditas",
        commodities,
        default=commodities
    )

    st.markdown("---")
    st.markdown("**NAVIGASI**")
    menu = st.radio(
        "Pilih halaman",
        [
            "Dashboard Utama",
            "Statistik Produksi",
            "Statistik Harga",
            "Peta Persebaran",
            "Data Cabai"
        ],
        label_visibility="collapsed"
    )

    st.markdown("---")
    st.caption("Sumber: Database SIMONICA-SU")
    if st.button("↻ Muat ulang data", use_container_width=True):
        st.cache_data.clear()
        st.rerun()

filtered_df = df[
    df["tahun"].isin(selected_years)
    & df["kabupaten"].isin(selected_districts)
    & df["komoditas"].isin(selected_commodities)
].copy()

if filtered_df.empty:
    st.warning("Tidak ada data sesuai filter. Silakan ubah pilihan filter di sidebar.")
    st.stop()

# --------------------------- HEADER ----------------------
st.markdown("""
<div class="hero">
    <div class="hero-kicker">Agricultural Data Intelligence • Sumatera Utara</div>
    <h1>🌶️ Sistem Monitoring Cabai Sumatera Utara</h1>
    <p>Informasi terintegrasi produksi, harga produsen, dan harga konsumen cabai
    merah keriting serta cabai rawit berdasarkan kabupaten/kota.</p>
</div>
""", unsafe_allow_html=True)

left, right = st.columns([4, 1])
with left:
    st.markdown(f"**{menu}**")
    st.caption(
        f"Menampilkan {len(filtered_df):,} baris data • "
        f"{len(selected_years)} tahun • {len(selected_districts)} wilayah terpilih"
    )
with right:
    st.markdown(
        "<div style='text-align:right;color:#718078;font-size:.78rem;padding-top:.4rem'>"
        "Pembaruan otomatis mengikuti database<br><b>Cache aplikasi: 5 menit</b></div>",
        unsafe_allow_html=True
    )

# ---------------------- CHART HELPERS --------------------
CHART_COLORS = ["#26745a", "#c94b4b", "#e2a84b", "#6d8fbd", "#7d6aa8"]

def style_figure(fig, height=360):
    fig.update_layout(
        height=height,
        template="plotly_white",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="DM Sans, sans-serif", color="#34483e", size=12),
        margin=dict(l=18, r=18, t=55, b=25),
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="right",
            x=1
        ),
        title=dict(font=dict(size=15, color="#172b25"))
    )
    fig.update_xaxes(showgrid=False, linecolor="#e4ebe6")
    fig.update_yaxes(gridcolor="#edf1ee", zeroline=False)
    return fig

def rupiah(value):
    if pd.isna(value):
        return "-"
    return f"Rp {value:,.0f}".replace(",", ".")

def make_map_data(data):
    map_df = (
        data.groupby("kabupaten", as_index=False)
        .agg(
            produksi_kw=("produksi_kw", "sum"),
            harga_produsen=("harga_produsen_per_kg", "mean"),
            harga_konsumen=("harga_konsumen_per_kg", "mean"),
            jumlah_data=("kode_cabai", "count")
        )
    )
    map_df["lat"] = map_df["kabupaten"].map(
        lambda name: LOKASI_SUMUT.get(name, (None, None))[0]
    )
    map_df["lon"] = map_df["kabupaten"].map(
        lambda name: LOKASI_SUMUT.get(name, (None, None))[1]
    )
    return map_df.dropna(subset=["lat", "lon"])


# ---------------------- DASHBOARD UTAMA ------------------
if menu == "Dashboard Utama":
    total_production = filtered_df["produksi_kw"].sum(min_count=1)
    avg_producer = filtered_df["harga_produsen_per_kg"].mean()
    avg_consumer = filtered_df["harga_konsumen_per_kg"].mean()
    district_count = filtered_df["kabupaten"].nunique()

    st.markdown('<div class="section-title">Ringkasan indikator</div>', unsafe_allow_html=True)
    st.markdown('<div class="section-caption">Ikhtisar berdasarkan filter yang sedang dipilih.</div>', unsafe_allow_html=True)

    k1, k2, k3, k4 = st.columns(4)
    k1.metric("Total Produksi", f"{total_production:,.2f} kw" if pd.notna(total_production) else "-")
    k2.metric("Rata-rata Harga Produsen", rupiah(avg_producer))
    k3.metric("Rata-rata Harga Konsumen", rupiah(avg_consumer))
    k4.metric("Kabupaten/Kota", f"{district_count}")

    st.markdown("")
    chart_col, map_col = st.columns([1.05, 1.2], gap="large")

    with chart_col:
        st.markdown('<div class="section-title">Produksi per komoditas</div>', unsafe_allow_html=True)
        st.markdown('<div class="section-caption">Total produksi untuk setiap jenis cabai.</div>', unsafe_allow_html=True)
        production_by_commodity = (
            filtered_df.groupby("komoditas", as_index=False)["produksi_kw"].sum()
        )
        fig = px.bar(
            production_by_commodity,
            x="komoditas",
            y="produksi_kw",
            color="komoditas",
            text_auto=".2s",
            color_discrete_sequence=CHART_COLORS,
            labels={"komoditas": "Komoditas", "produksi_kw": "Produksi (kw)"}
        )
        fig.update_traces(marker_line_width=0, textposition="outside")
        fig = style_figure(fig, 350)
        st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})

    with map_col:
        st.markdown('<div class="section-title">Peta persebaran wilayah</div>', unsafe_allow_html=True)
        st.markdown('<div class="section-caption">Ukuran titik menunjukkan total produksi cabai.</div>', unsafe_allow_html=True)
        map_df = make_map_data(filtered_df)
        if not map_df.empty:
            fig_map = px.scatter_mapbox(
                map_df,
                lat="lat",
                lon="lon",
                size="produksi_kw",
                color="produksi_kw",
                hover_name="kabupaten",
                hover_data={
                    "produksi_kw": ":,.2f",
                    "harga_produsen": ":,.0f",
                    "harga_konsumen": ":,.0f",
                    "lat": False,
                    "lon": False
                },
                color_continuous_scale=["#dcefe4", "#26745a", "#102d25"],
                size_max=24,
                zoom=5.1,
                center={"lat": 2.1, "lon": 98.8},
                mapbox_style="open-street-map"
            )
            fig_map.update_layout(
                height=350,
                margin=dict(l=0, r=0, t=0, b=0),
                paper_bgcolor="rgba(0,0,0,0)"
            )
            st.plotly_chart(fig_map, use_container_width=True, config={"displayModeBar": False})
            missing = sorted(set(filtered_df["kabupaten"]) - set(map_df["kabupaten"]))
            if missing:
                st.caption("Lokasi belum dipetakan: " + ", ".join(missing))
        else:
            st.info("Belum ada wilayah terpilih yang memiliki titik peta.")

    st.markdown('<div class="section-title">Perkembangan produksi</div>', unsafe_allow_html=True)
    st.markdown('<div class="section-caption">Tren total produksi menurut tahun dan komoditas.</div>', unsafe_allow_html=True)
    trend = filtered_df.groupby(["tahun", "komoditas"], as_index=False)["produksi_kw"].sum()
    fig_trend = px.line(
        trend, x="tahun", y="produksi_kw", color="komoditas",
        markers=True, color_discrete_sequence=CHART_COLORS,
        labels={"tahun": "Tahun", "produksi_kw": "Produksi (kw)", "komoditas": "Komoditas"}
    )
    fig_trend.update_traces(line_width=3, marker_size=8)
    st.plotly_chart(style_figure(fig_trend, 330), use_container_width=True, config={"displayModeBar": False})


# ---------------------- STATISTIK PRODUKSI ----------------
elif menu == "Statistik Produksi":
    st.markdown('<div class="section-title">Analisis produksi cabai</div>', unsafe_allow_html=True)
    st.markdown('<div class="section-caption">Bandingkan produksi menurut tahun, komoditas, dan kabupaten/kota.</div>', unsafe_allow_html=True)

    trend = filtered_df.groupby(["tahun", "komoditas"], as_index=False)["produksi_kw"].sum()
    fig = px.line(
        trend, x="tahun", y="produksi_kw", color="komoditas",
        markers=True, color_discrete_sequence=CHART_COLORS,
        labels={"tahun": "Tahun", "produksi_kw": "Produksi (kw)", "komoditas": "Komoditas"},
        title="Perkembangan produksi cabai"
    )
    fig.update_traces(line_width=3, marker_size=8)
    st.plotly_chart(style_figure(fig, 380), use_container_width=True)

    by_district = filtered_df.groupby(["kabupaten", "komoditas"], as_index=False)["produksi_kw"].sum()
    fig2 = px.bar(
        by_district, x="kabupaten", y="produksi_kw", color="komoditas",
        barmode="group", color_discrete_sequence=CHART_COLORS,
        labels={"kabupaten": "Kabupaten/Kota", "produksi_kw": "Produksi (kw)", "komoditas": "Komoditas"},
        title="Produksi berdasarkan kabupaten/kota"
    )
    fig2.update_layout(xaxis_tickangle=-40)
    st.plotly_chart(style_figure(fig2, 440), use_container_width=True)


# ------------------------ STATISTIK HARGA -----------------
elif menu == "Statistik Harga":
    st.markdown('<div class="section-title">Analisis harga cabai</div>', unsafe_allow_html=True)
    st.markdown('<div class="section-caption">Pantau pergerakan harga produsen dan konsumen.</div>', unsafe_allow_html=True)

    price_type = st.segmented_control(
        "Jenis harga",
        ["Harga Produsen", "Harga Konsumen"],
        default="Harga Produsen"
    )
    price_column = "harga_produsen_per_kg" if price_type == "Harga Produsen" else "harga_konsumen_per_kg"

    yearly_price = filtered_df.groupby(["tahun", "komoditas"], as_index=False)[price_column].mean()
    fig = px.line(
        yearly_price, x="tahun", y=price_column, color="komoditas",
        markers=True, color_discrete_sequence=CHART_COLORS,
        labels={"tahun": "Tahun", price_column: "Harga (Rp/kg)", "komoditas": "Komoditas"},
        title=f"Perkembangan {price_type.lower()} cabai"
    )
    fig.update_traces(line_width=3, marker_size=8)
    st.plotly_chart(style_figure(fig, 370), use_container_width=True)

    district_price = filtered_df.groupby(["kabupaten", "komoditas"], as_index=False)[price_column].mean()
    fig2 = px.bar(
        district_price, x="kabupaten", y=price_column, color="komoditas",
        barmode="group", color_discrete_sequence=CHART_COLORS,
        labels={"kabupaten": "Kabupaten/Kota", price_column: "Harga (Rp/kg)", "komoditas": "Komoditas"},
        title=f"Perbandingan {price_type.lower()} per kabupaten/kota"
    )
    fig2.update_layout(xaxis_tickangle=-40)
    st.plotly_chart(style_figure(fig2, 440), use_container_width=True)


# ------------------------- PETA ---------------------------
elif menu == "Peta Persebaran":
    st.markdown('<div class="section-title">Peta persebaran cabai Sumatera Utara</div>', unsafe_allow_html=True)
    st.markdown('<div class="section-caption">Pilih indikator untuk melihat perbedaan antarwilayah.</div>', unsafe_allow_html=True)

    indicator = st.selectbox(
        "Indikator peta",
        ["Produksi (kw)", "Harga produsen (Rp/kg)", "Harga konsumen (Rp/kg)"]
    )
    indicator_map = {
        "Produksi (kw)": "produksi_kw",
        "Harga produsen (Rp/kg)": "harga_produsen",
        "Harga konsumen (Rp/kg)": "harga_konsumen"
    }
    map_df = make_map_data(filtered_df)
    value_col = indicator_map[indicator]

    if not map_df.empty:
        fig_map = px.scatter_mapbox(
            map_df,
            lat="lat",
            lon="lon",
            size="produksi_kw",
            color=value_col,
            hover_name="kabupaten",
            hover_data={
                "produksi_kw": ":,.2f",
                "harga_produsen": ":,.0f",
                "harga_konsumen": ":,.0f",
                "lat": False,
                "lon": False
            },
            color_continuous_scale=["#e8f3ed", "#70ad8c", "#1d5142"],
            size_max=30,
            zoom=5.0,
            center={"lat": 2.1, "lon": 98.8},
            mapbox_style="open-street-map"
        )
        fig_map.update_layout(height=620, margin=dict(l=0, r=0, t=10, b=0))
        st.plotly_chart(fig_map, use_container_width=True)
        st.caption(
            "Catatan: titik menunjukkan perkiraan pusat ibu kota kabupaten/kota, "
            "bukan batas administrasi atau lokasi lahan produksi."
        )
    else:
        st.info("Tidak ada lokasi yang dapat ditampilkan berdasarkan filter saat ini.")


# ------------------------- DATA CABAI ---------------------
elif menu == "Data Cabai":
    st.markdown('<div class="section-title">Data produksi dan harga cabai</div>', unsafe_allow_html=True)
    st.markdown('<div class="section-caption">Cari, telusuri, dan unduh data sesuai filter yang dipilih.</div>', unsafe_allow_html=True)

    search_text = st.text_input("Cari kode, kabupaten, atau komoditas", placeholder="Contoh: Asahan atau Cabai Rawit")
    table_df = filtered_df.copy()

    if search_text:
        mask = (
            table_df["kode_cabai"].astype(str).str.contains(search_text, case=False, na=False)
            | table_df["kabupaten"].astype(str).str.contains(search_text, case=False, na=False)
            | table_df["komoditas"].astype(str).str.contains(search_text, case=False, na=False)
        )
        table_df = table_df[mask]

    display_df = table_df[
        [
            "kode_cabai", "tahun", "kabupaten", "komoditas",
            "produksi_kw", "harga_produsen_per_kg", "harga_konsumen_per_kg"
        ]
    ].copy()
    display_df.columns = [
        "Kode Cabai", "Tahun", "Kabupaten/Kota", "Komoditas",
        "Produksi (kw)", "Harga Produsen (Rp/kg)", "Harga Konsumen (Rp/kg)"
    ]

    st.caption(f"{len(display_df):,} baris data ditemukan")
    st.dataframe(
        display_df,
        use_container_width=True,
        hide_index=True,
        height=520,
        column_config={
            "Produksi (kw)": st.column_config.NumberColumn(format="%.2f"),
            "Harga Produsen (Rp/kg)": st.column_config.NumberColumn(format="Rp %d"),
            "Harga Konsumen (Rp/kg)": st.column_config.NumberColumn(format="Rp %d")
        }
    )

    csv = display_df.to_csv(index=False).encode("utf-8-sig")
    st.download_button(
        "⬇️ Unduh data CSV",
        data=csv,
        file_name="data_cabai_sumatera_utara.csv",
        mime="text/csv",
        type="primary"
    )

# --------------------------- FOOTER -----------------------
st.markdown("---")
st.markdown(
    "<div style='display:flex;justify-content:space-between;gap:12px;flex-wrap:wrap;"
    "color:#718078;font-size:.76rem'>"
    "<span><b style='color:#1d5142'>SIMONICA-SU</b> · Sistem Monitoring Cabai Sumatera Utara</span>"
    "<span>Data ditampilkan berdasarkan database pusat Neon</span>"
    "</div>",
    unsafe_allow_html=True
)
