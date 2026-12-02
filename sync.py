import streamlit as st
import pandas as pd
import psycopg2
import plotly.express as px
import plotly.graph_objects as go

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
@import url('https://fonts.googleapis.com/css2?family=Nunito+Sans:wght@400;500;600;700;800&family=Nunito:wght@600;700;800;900&display=swap');

:root {
    --canvas: #F7ECE7;
    --paper: #FFFCFA;
    --paper-warm: #FFF7F2;
    --maroon: #743B3D;
    --maroon-deep: #603033;
    --maroon-soft: #92585A;
    --chili: #C94E45;
    --chili-soft: #F2D8D1;
    --leaf: #64835E;
    --leaf-soft: #E5EDE1;
    --gold: #D7A34B;
    --ink: #282321;
    --muted: #77716E;
    --line: #EADBD4;
}

html, body, [class*="css"] {
    font-family: 'Nunito Sans', sans-serif;
    color: var(--ink);
}
.stApp {
    background: var(--canvas);
}
[data-testid="stHeader"] {
    background: rgba(247,236,231,.94);
}
.block-container {
    padding-top: 1.55rem;
    padding-bottom: 2.5rem;
    max-width: 1500px;
}
section[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #784143 0%, #693638 100%);
    border-right: 1px solid #875052;
}
section[data-testid="stSidebar"] * {
    color: #FFF8F4;
}
section[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p,
section[data-testid="stSidebar"] [data-testid="stCaptionContainer"] {
    color: #EBD9D4 !important;
}
section[data-testid="stSidebar"] hr {
    border-color: rgba(255,245,239,.24);
}
section[data-testid="stSidebar"] [data-baseweb="select"] > div {
    background: #FFF9F6 !important;
    border: 1px solid #E7CFC7 !important;
    border-radius: 11px !important;
}
section[data-testid="stSidebar"] [data-baseweb="select"] * {
    color: #302827 !important;
}
section[data-testid="stSidebar"] [data-testid="stMultiSelect"] [data-baseweb="tag"] {
    background: #F0D8D1 !important;
    border: 1px solid #E6C5BB !important;
    border-radius: 8px !important;
}
section[data-testid="stSidebar"] [data-testid="stMultiSelect"] [data-baseweb="tag"] * {
    color: #65383A !important;
}
section[data-testid="stSidebar"] [data-testid="stRadio"] label {
    padding: .30rem .15rem;
}
section[data-testid="stSidebar"] [data-testid="stRadio"] label p {
    font-weight: 600;
}
section[data-testid="stSidebar"] .stButton button {
    background: rgba(255,248,244,.12);
    color: #FFF8F4;
    border: 1px solid rgba(255,248,244,.35);
}
section[data-testid="stSidebar"] .stButton button:hover {
    background: rgba(255,248,244,.22);
    border-color: #FFF8F4;
}
.brand-mark {
    display: flex;
    align-items: center;
    gap: 12px;
    margin: .35rem 0 1.15rem 0;
}
.brand-icon {
    width: 48px;
    height: 48px;
    display: flex;
    align-items: center;
    justify-content: center;
    border-radius: 15px;
    background: #F8E9E2;
    color: var(--maroon);
    font-size: 25px;
    box-shadow: 0 5px 14px rgba(47,18,19,.13);
}
.brand-name {
    font-family: 'Nunito', sans-serif;
    font-size: 1.16rem;
    font-weight: 900;
    letter-spacing: .035em;
    color: #FFFFFF;
}
.brand-sub {
    color: #EBD9D4;
    font-size: .70rem;
    line-height: 1.35;
    margin-top: 2px;
}
.sidebar-kicker {
    color: #F6D8CE;
    font-size: .70rem;
    font-weight: 800;
    letter-spacing: .11em;
    text-transform: uppercase;
    margin: .3rem 0 .45rem 0;
}
.hero {
    position: relative;
    overflow: hidden;
    background: var(--paper);
    border: 1px solid var(--line);
    border-radius: 21px;
    padding: 1.55rem 1.8rem 1.5rem 1.8rem;
    margin-bottom: 1.25rem;
    box-shadow: 0 7px 22px rgba(91,52,43,.045);
}
.hero:after {
    content: "🌶";
    position: absolute;
    right: 28px;
    top: 13px;
    font-size: 3.3rem;
    opacity: .10;
    transform: rotate(-22deg);
    pointer-events: none;
}
.hero-kicker {
    color: var(--maroon-soft);
    text-transform: uppercase;
    letter-spacing: .12em;
    font-size: .69rem;
    font-weight: 800;
}
.hero h1 {
    color: var(--maroon);
    font-family: 'Nunito', sans-serif;
    font-size: 2.35rem;
    line-height: 1.12;
    margin: .35rem 0 .12rem 0;
    font-weight: 900;
    letter-spacing: -.035em;
}
.hero h3 {
    color: var(--ink);
    font-family: 'Nunito Sans', sans-serif;
    font-size: 1.02rem;
    line-height: 1.4;
    margin: 0 0 .55rem 0;
    font-weight: 800;
}
.hero p {
    color: var(--muted);
    margin: 0;
    max-width: 900px;
    font-size: .91rem;
    line-height: 1.6;
}
.section-title {
    color: var(--ink);
    font-family: 'Nunito', sans-serif;
    font-size: 1.16rem;
    font-weight: 900;
    margin: .35rem 0 .15rem 0;
}
.section-caption {
    color: var(--muted);
    font-size: .82rem;
    margin-bottom: .8rem;
}
div[data-testid="stMetric"] {
    background: var(--paper);
    border: 1px solid var(--line);
    border-radius: 16px;
    padding: 15px 17px;
    box-shadow: 0 5px 16px rgba(91,52,43,.04);
}
div[data-testid="stMetricLabel"] {
    color: var(--muted);
    font-weight: 700;
}
div[data-testid="stMetricValue"] {
    color: var(--maroon);
    font-family: 'Nunito', sans-serif;
    font-weight: 900;
}
div[data-testid="stMetricDelta"] {
    font-size: .75rem;
}
div[data-testid="stPlotlyChart"] {
    background: var(--paper);
    border: 1px solid var(--line);
    border-radius: 17px;
    padding: 7px 7px 2px 7px;
    box-shadow: 0 5px 16px rgba(91,52,43,.035);
}
div[data-testid="stDataFrame"] {
    background: var(--paper);
    border: 1px solid var(--line);
    border-radius: 15px;
    overflow: hidden;
}
.stButton button, .stDownloadButton button {
    border-radius: 11px;
    font-weight: 800;
    border-color: #D9B8AE;
}
.stButton button[kind="primary"], .stDownloadButton button[kind="primary"] {
    background: var(--maroon);
    border-color: var(--maroon);
    color: white;
}
.stButton button[kind="primary"]:hover, .stDownloadButton button[kind="primary"]:hover {
    background: var(--maroon-deep);
    border-color: var(--maroon-deep);
}
div[data-testid="stAlert"] {
    border-radius: 13px;
}
div[data-testid="stTextInput"] input {
    border-radius: 10px;
    background: var(--paper);
}
div[data-testid="stSelectbox"] > div > div {
    border-radius: 10px;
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
            <div class="brand-sub">Monitoring data cabai<br>Sumatera Utara</div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("---")
    st.markdown('<div class="sidebar-kicker">Atur tampilan data</div>', unsafe_allow_html=True)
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
    st.markdown('<div class="sidebar-kicker">Jelajahi SIMONICA</div>', unsafe_allow_html=True)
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
    <div class="hero-kicker">Informasi pertanian • Sumatera Utara</div>
    <h1>SIMONICA-SU</h1>
    <h3>Sistem Monitoring Cabai Sumatera Utara</h3>
    <p>Platform informasi terintegrasi untuk memantau produksi, harga produsen,
    dan harga konsumen cabai merah keriting serta cabai rawit menurut wilayah
    kabupaten/kota di Sumatera Utara.</p>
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
CHART_COLORS = ["#C94E45", "#64835E", "#D7A34B", "#A87978", "#8B9EAE"]

def style_figure(fig, height=360):
    fig.update_layout(
        height=height,
        template="plotly_white",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Nunito Sans, sans-serif", color="#39312E", size=12),
        margin=dict(l=18, r=18, t=55, b=25),
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="right",
            x=1
        ),
        title=dict(font=dict(size=15, color="#282321", family="Nunito Sans, sans-serif"))
    )
    fig.update_xaxes(showgrid=False, linecolor="#EADBD4")
    fig.update_yaxes(gridcolor="#F0E5E0", zeroline=False)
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

def build_sumut_map(map_df, value_col="produksi_kw", height=390):
    """Peta titik Sumut berbasis koordinat perkiraan pusat kabupaten/kota."""
    if map_df.empty:
        return None

    values = pd.to_numeric(map_df[value_col], errors="coerce").fillna(0)
    max_value = float(values.max()) if len(values) else 0
    if max_value > 0:
        marker_sizes = 10 + (values / max_value) * 20
    else:
        marker_sizes = [12] * len(map_df)

    hover_text = []
    for _, row in map_df.iterrows():
        hover_text.append(
            f"<b>{row['kabupaten']}</b><br>"
            f"Produksi: {row['produksi_kw']:,.2f} kw<br>"
            f"Harga produsen: {rupiah(row['harga_produsen'])}<br>"
            f"Harga konsumen: {rupiah(row['harga_konsumen'])}<br>"
            f"Jumlah catatan: {int(row['jumlah_data'])}"
        )

    fig = go.Figure(
        go.Scattergeo(
            lon=map_df["lon"],
            lat=map_df["lat"],
            text=hover_text,
            hoverinfo="text",
            mode="markers+text",
            textposition="top center",
            textfont=dict(size=8, color="#5C4140"),
            marker=dict(
                size=marker_sizes,
                color=values,
                colorscale=[
                    [0, "#F0C9BE"],
                    [0.5, "#D77B6F"],
                    [1, "#8A3D40"]
                ],
                cmin=float(values.min()) if len(values) else 0,
                cmax=max_value if max_value > 0 else 1,
                colorbar=dict(title=(
                    "Produksi (kw)" if value_col == "produksi_kw"
                    else "Harga (Rp/kg)"
                )),
                line=dict(color="#FFFDFC", width=1.5),
                opacity=.88,
                sizemode="diameter"
            )
        )
    )
    fig.update_geos(
        scope="asia",
        projection_type="mercator",
        projection_scale=5.8,
        center=dict(lat=2.1, lon=98.8),
        lataxis=dict(range=[-1.5, 5.5], showgrid=True, gridcolor="#EADBD4"),
        lonaxis=dict(range=[96.3, 101.5], showgrid=True, gridcolor="#EADBD4"),
        showland=True,
        landcolor="#F4E7E0",
        showocean=True,
        oceancolor="#F4F7F5",
        showlakes=True,
        lakecolor="#DCE9E8",
        showcountries=True,
        countrycolor="#D6C3BC",
        showcoastlines=True,
        coastlinecolor="#C9AAA0",
        bgcolor="rgba(0,0,0,0)"
    )
    fig.update_layout(
        height=height,
        margin=dict(l=5, r=5, t=10, b=5),
        paper_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Nunito Sans, sans-serif", color="#39312E")
    )
    return fig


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
    chart_col, donut_col = st.columns([1.15, .85], gap="large")

    production_by_commodity = (
        filtered_df.groupby("komoditas", as_index=False)["produksi_kw"].sum()
    )

    with chart_col:
        st.markdown('<div class="section-title">Produksi per komoditas</div>', unsafe_allow_html=True)
        st.markdown('<div class="section-caption">Bandingkan total produksi dari setiap jenis cabai.</div>', unsafe_allow_html=True)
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
        st.plotly_chart(style_figure(fig, 340), use_container_width=True, config={"displayModeBar": False})

    with donut_col:
        st.markdown('<div class="section-title">Komposisi produksi</div>', unsafe_allow_html=True)
        st.markdown('<div class="section-caption">Proporsi produksi tiap komoditas.</div>', unsafe_allow_html=True)
        fig_donut = px.pie(
            production_by_commodity,
            names="komoditas",
            values="produksi_kw",
            hole=.62,
            color="komoditas",
            color_discrete_sequence=CHART_COLORS
        )
        fig_donut.update_traces(
            textposition="outside",
            textinfo="percent",
            hole=0.62,
            marker=dict(line=dict(color="#FFFCFA", width=4))
        )
        fig_donut.update_layout(
            showlegend=True,
            legend=dict(orientation="h", y=-.08, x=.5, xanchor="center"),
            annotations=[dict(
                text="Produksi<br><b>Total</b>",
                x=.5, y=.5, showarrow=False,
                font=dict(size=13, color="#743B3D", family="Nunito Sans")
            )]
        )
        st.plotly_chart(style_figure(fig_donut, 340), use_container_width=True, config={"displayModeBar": False})

    st.markdown('<div class="section-title">Peta persebaran wilayah</div>', unsafe_allow_html=True)
    st.markdown('<div class="section-caption">Titik menunjukkan perkiraan pusat kabupaten/kota; ukuran titik mengikuti total produksi.</div>', unsafe_allow_html=True)
    map_df = make_map_data(filtered_df)
    if not map_df.empty:
        fig_map = build_sumut_map(map_df, "produksi_kw", 430)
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
        fig_map = build_sumut_map(map_df, value_col, 590)
        st.plotly_chart(fig_map, use_container_width=True, config={"displayModeBar": False})
        st.caption(
            "Catatan: titik menunjukkan perkiraan pusat kabupaten/kota, "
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
    "color:#77716E;font-size:.76rem'>"
    "<span><b style='color:#743B3D'>SIMONICA-SU</b> · Sistem Monitoring Cabai Sumatera Utara</span>"
    "<span>Data ditampilkan berdasarkan database pusat Neon</span>"
    "</div>",
    unsafe_allow_html=True
)
