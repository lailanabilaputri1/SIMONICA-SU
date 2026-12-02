import streamlit as st
import pandas as pd
import psycopg2
import plotly.express as px
import plotly.graph_objects as go

st.set_page_config(
    page_title="SIMONICA-SU",
    page_icon="🌶️",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&family=Manrope:wght@500;600;700;800&display=swap');

:root {
    --canvas: #F5F2E9;
    --surface: #FFFEFA;
    --surface-soft: #F0EDE3;
    --ink: #252522;
    --muted: #77756D;
    --red: #D74738;
    --red-dark: #8E2931;
    --maroon: #4C2028;
    --green: #527A4B;
    --line: #E7E1D5;
}

html, body, [class*="css"] {
    font-family: 'DM Sans', sans-serif;
    color: var(--ink);
}
.stApp {
    background:
        radial-gradient(ellipse at 92% 0%, rgba(215,71,56,.09), transparent 27%),
        var(--canvas);
}
[data-testid="stHeader"] { background: rgba(245,242,233,.94); }
.block-container {
    max-width: 1480px;
    padding-top: 1.35rem;
    padding-bottom: 2.5rem;
}

/* Sidebar: rich, grounded burgundy */
section[data-testid="stSidebar"] {
    background: linear-gradient(165deg, #482029 0%, #702832 58%, #9C3438 100%);
    border-right: 1px solid rgba(255,255,255,.12);
}
section[data-testid="stSidebar"] * { color: #FFF9F2 !important; }
section[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p,
section[data-testid="stSidebar"] [data-testid="stCaptionContainer"] {
    color: #EAD9D3 !important;
}
section[data-testid="stSidebar"] hr {
    border-color: rgba(255,255,255,.20);
    margin: 1.1rem 0;
}
section[data-testid="stSidebar"] [data-baseweb="select"] > div {
    background: #FFFDF8 !important;
    border: 1px solid #E9D8CE !important;
    border-radius: 10px !important;
}
section[data-testid="stSidebar"] [data-baseweb="select"] * { color: #35282A !important; }
section[data-testid="stSidebar"] [data-testid="stMultiSelect"] [data-baseweb="tag"] {
    background: #F6D9CF !important;
    border: 1px solid #E8BDB0 !important;
    border-radius: 7px !important;
}
section[data-testid="stSidebar"] [data-testid="stMultiSelect"] [data-baseweb="tag"] * {
    color: #702832 !important;
}
section[data-testid="stSidebar"] .stButton button {
    background: rgba(255,255,255,.12) !important;
    border: 1px solid rgba(255,255,255,.42) !important;
    color: #FFF9F2 !important;
    border-radius: 10px !important;
    font-weight: 700 !important;
    transition: .2s ease;
}
section[data-testid="stSidebar"] .stButton button:hover {
    background: rgba(255,255,255,.22) !important;
    border-color: rgba(255,255,255,.7) !important;
}
.brand-wrap { display:flex; align-items:center; gap:12px; margin:.35rem 0 1rem; }
.brand-logo {
    width:48px; height:48px; border-radius:14px;
    background:#FFF9F2; color:#A83235;
    display:flex; align-items:center; justify-content:center;
    font-size:25px; box-shadow:0 8px 20px rgba(20,8,10,.20);
}
.brand-main {
    font-family:'Manrope',sans-serif; font-size:1.08rem;
    font-weight:800; letter-spacing:.01em; color:#FFF !important;
}
.brand-sub { font-size:.70rem; line-height:1.35; color:#EAD9D3 !important; }
.side-label {
    margin-top:.3rem; color:#F2C9BD !important;
    font-size:.69rem; font-weight:800; text-transform:uppercase; letter-spacing:.13em;
}
section[data-testid="stSidebar"] [role="radiogroup"] label {
    padding:.28rem .45rem; border-radius:8px;
}
section[data-testid="stSidebar"] [role="radiogroup"] label:hover {
    background:rgba(255,255,255,.10);
}

/* Main hero: editorial dashboard header, not floating decorations */
.hero {
    position:relative; overflow:hidden;
    background:linear-gradient(112deg, #482029 0%, #702832 66%, #A63839 100%);
    border-radius:22px; padding:1.8rem 2rem;
    box-shadow:0 14px 30px rgba(76,32,40,.16);
    margin-bottom:1.35rem;
}
.hero:after {
    content:""; position:absolute; width:300px; height:300px;
    right:-105px; top:-145px; border-radius:50%;
    border:1px solid rgba(255,255,255,.16);
    box-shadow:0 0 0 26px rgba(255,255,255,.035), 0 0 0 54px rgba(255,255,255,.025);
}
.hero-grid {
    display:grid; grid-template-columns:1.6fr .55fr;
    gap:20px; align-items:center; position:relative; z-index:1;
}
.hero-kicker {
    color:#F5B9A7; font-size:.68rem; font-weight:800;
    letter-spacing:.16em; text-transform:uppercase;
}
.hero h1 {
    margin:.3rem 0 .1rem; font-family:'Manrope',sans-serif;
    font-size:2.65rem; line-height:1.08; color:#FFF9F2; font-weight:800;
    letter-spacing:-.04em;
}
.hero h3 { margin:.45rem 0 .65rem; font-size:1rem; color:#FFE8DE; font-weight:700; }
.hero p { margin:0; color:#F1DDD5; line-height:1.65; font-size:.88rem; max-width:780px; }
.hero-badges { display:flex; flex-wrap:wrap; gap:8px; margin-top:1.05rem; }
.hero-badge {
    background:rgba(255,255,255,.10); border:1px solid rgba(255,255,255,.22);
    border-radius:8px; padding:.38rem .65rem; font-size:.72rem;
    font-weight:600; color:#FFF7F0;
}
.hero-art {
    min-height:145px; display:flex; align-items:center; justify-content:center;
    position:relative;
}
.hero-art:before {
    content:""; width:138px; height:138px; border-radius:50%;
    background:radial-gradient(circle, rgba(255,214,166,.22), rgba(255,214,166,0) 68%);
    position:absolute;
}
.chili-float {
    position:relative; z-index:1; font-size:5.1rem;
    filter:drop-shadow(0 12px 10px rgba(24,8,10,.28));
    transform:rotate(-25deg);
}
.chili-2, .chili-3, .blob { display:none; }

.section-title {
    color:#292622; font-family:'Manrope',sans-serif;
    font-size:1.08rem; font-weight:800; margin:.35rem 0 .12rem;
}
.section-caption { color:var(--muted); font-size:.80rem; margin-bottom:.78rem; }
div[data-testid="stMetric"] {
    background:var(--surface); border:1px solid var(--line);
    border-radius:15px; padding:15px 16px 13px;
    box-shadow:0 7px 18px rgba(55,42,28,.055);
    min-height:112px;
}
div[data-testid="stMetric"]:before {
    content:""; display:block; width:30px; height:4px;
    border-radius:10px; background:var(--red); margin-bottom:10px;
}
div[data-testid="stMetricLabel"] { color:#77736B; font-weight:700; font-size:.78rem; }
div[data-testid="stMetricValue"] {
    color:#782B32; font-family:'Manrope',sans-serif;
    font-weight:800; font-size:1.55rem;
}
div[data-testid="stMetricDelta"] { font-size:.72rem; }

div[data-testid="stPlotlyChart"] {
    background:var(--surface); border:1px solid var(--line);
    border-radius:15px; padding:8px 8px 3px;
    box-shadow:0 7px 18px rgba(55,42,28,.045);
}
div[data-testid="stDataFrame"] {
    background:var(--surface); border:1px solid var(--line);
    border-radius:13px; overflow:hidden;
}
.stButton button, .stDownloadButton button {
    border-radius:10px; font-weight:700; min-height:2.5rem;
}
.stButton button[kind="primary"], .stDownloadButton button[kind="primary"] {
    background:linear-gradient(100deg,#A92F36,#D74738);
    border:none; color:white;
}
div[data-testid="stAlert"] { border-radius:12px; }
footer, #MainMenu { visibility:hidden; }

@media (max-width: 850px) {
    .hero-grid { grid-template-columns:1fr; }
    .hero-art { display:none; }
    .hero h1 { font-size:2.1rem; }
}
</style>
""", unsafe_allow_html=True)

def get_database_url():
    try:
        return st.secrets["datacabaisumut"]["url"]
    except (KeyError, TypeError):
        st.error("Konfigurasi database tidak ditemukan. Periksa Secrets Streamlit.")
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

@st.cache_data(ttl=300, show_spinner="Mengambil data terbaru dari database...")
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

LOKASI_SUMUT = {
    "Asahan": (2.98, 99.62), "Batu Bara": (3.17, 99.50), "Dairi": (2.74, 98.32),
    "Deli Serdang": (3.56, 98.87), "Humbang Hasundutan": (2.26, 98.73),
    "Karo": (3.10, 98.49), "Labuhanbatu": (2.10, 99.83), "Labuhanbatu Selatan": (1.90, 100.10),
    "Labuhanbatu Utara": (2.58, 99.63), "Langkat": (3.76, 98.45), "Mandailing Natal": (0.86, 99.56),
    "Nias": (1.28, 97.61), "Nias Barat": (0.87, 97.53), "Nias Selatan": (0.57, 97.80),
    "Nias Utara": (1.32, 97.55), "Padang Lawas": (1.45, 99.98), "Padang Lawas Utara": (1.42, 99.62),
    "Pakpak Bharat": (2.56, 98.32), "Samosir": (2.64, 98.70), "Serdang Bedagai": (3.49, 99.15),
    "Simalungun": (2.96, 99.05), "Tapanuli Selatan": (1.55, 99.27), "Tapanuli Tengah": (1.69, 98.83),
    "Tapanuli Utara": (2.02, 98.97), "Toba": (2.33, 99.07), "Kota Medan": (3.59, 98.67),
    "Medan": (3.59, 98.67), "Kota Binjai": (3.60, 98.48), "Binjai": (3.60, 98.48),
    "Kota Sibolga": (1.74, 98.78), "Sibolga": (1.74, 98.78), "Kota Tanjungbalai": (2.97, 99.80),
    "Tanjungbalai": (2.97, 99.80), "Kota Pematangsiantar": (2.96, 99.06), "Pematangsiantar": (2.96, 99.06),
    "Kota Tebing Tinggi": (3.33, 99.16), "Tebing Tinggi": (3.33, 99.16),
    "Kota Padangsidimpuan": (1.38, 99.27), "Padangsidimpuan": (1.38, 99.27),
    "Kota Gunungsitoli": (1.28, 97.61), "Gunungsitoli": (1.28, 97.61),
}

with st.sidebar:
    st.markdown("""
    <div class="brand-wrap">
        <div class="brand-logo">🌶️</div>
        <div>
            <div class="brand-main">SIMONICA-SU</div>
            <div class="brand-sub">Sistem Monitoring Cabai<br>Sumatera Utara</div>
        </div>
    </div>
    """, unsafe_allow_html=True)
    st.markdown("---")
    st.markdown('<div class="side-label">Filter data</div>', unsafe_allow_html=True)
    st.caption("Pilih data yang ingin ditampilkan pada dashboard.")

try:
    df = load_data()
except Exception:
    st.error("Data belum dapat dimuat. Silakan periksa koneksi database.")
    st.stop()

if df.empty:
    st.warning("Belum terdapat data pada database pusat.")
    st.stop()

for col in ["produksi_kw", "harga_produsen_per_kg", "harga_konsumen_per_kg"]:
    df[col] = pd.to_numeric(df[col], errors="coerce")
df["tahun"] = pd.to_numeric(df["tahun"], errors="coerce")
df["kabupaten"] = df["kabupaten"].astype(str).str.strip()
df["komoditas"] = df["komoditas"].astype(str).str.strip()

with st.sidebar:
    years = sorted(df["tahun"].dropna().unique().tolist())
    districts = sorted(df["kabupaten"].dropna().unique().tolist())
    commodities = sorted(df["komoditas"].dropna().unique().tolist())

    selected_years = st.multiselect("Tahun", years, default=years, format_func=lambda v: str(int(v)))
    selected_districts = st.multiselect("Kabupaten/Kota", districts, default=districts)
    selected_commodities = st.multiselect("Komoditas", commodities, default=commodities)

    st.markdown("---")
    st.markdown('<div class="side-label">Menu navigasi</div>', unsafe_allow_html=True)
    menu = st.radio(
        "Pilih halaman",
        ["Dashboard Utama", "Statistik Produksi", "Statistik Harga", "Peta Persebaran", "Data Cabai"],
        label_visibility="collapsed"
    )
    st.markdown("---")
    st.caption("🔄 Sinkronisasi otomatis melalui GitHub Actions")
    if st.button("Muat ulang data", use_container_width=True):
        st.cache_data.clear()
        st.rerun()

filtered_df = df[
    df["tahun"].isin(selected_years)
    & df["kabupaten"].isin(selected_districts)
    & df["komoditas"].isin(selected_commodities)
].copy()

if filtered_df.empty:
    st.warning("Tidak ada data yang sesuai dengan filter saat ini.")
    st.stop()

st.markdown("""
<div class="hero">
    <div class="hero-grid">
        <div>
            <div class="hero-kicker">Chili data dashboard • Sumatera Utara</div>
            <h1>SIMONICA-SU</h1>
            <h3>Sistem Monitoring Cabai Sumatera Utara</h3>
            <p>Platform informasi terintegrasi untuk memantau data produksi, harga produsen,
            dan harga konsumen cabai merah keriting serta cabai rawit berdasarkan
            kabupaten/kota di Sumatera Utara.</p>
            <div class="hero-badges">
                <div class="hero-badge">🌶️ Produksi</div>
                <div class="hero-badge">💰 Harga</div>
                <div class="hero-badge">📍 Persebaran Wilayah</div>
                <div class="hero-badge">📊 Data Terintegrasi</div>
            </div>
        </div>
        <div class="hero-art">
            <div class="chili-float chili-1">🌶️</div>
        </div>
    </div>
</div>
""", unsafe_allow_html=True)

l1, l2 = st.columns([4,1])
with l1:
    st.markdown(f"**{menu}**")
    st.caption(f"Menampilkan {len(filtered_df):,} baris data • {len(selected_years)} tahun • {len(selected_districts)} wilayah terpilih")
with l2:
    st.markdown("<div style='text-align:right;color:#77756D;font-size:.76rem;padding-top:.2rem'>Cache tampilan<br><b>5 menit</b></div>", unsafe_allow_html=True)

CHART_COLORS = ["#D74738", "#5F8A52", "#E3A33B", "#6C8794", "#9A5960"]

def style_figure(fig, height=360):
    fig.update_layout(
        height=height,
        template="plotly_white",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(255,255,255,0)",
        font=dict(family="DM Sans, sans-serif", color="#34312C", size=12),
        margin=dict(l=18, r=18, t=48, b=30),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1,
                    font=dict(size=10)),
        title=dict(font=dict(size=15, color="#292622", family="Manrope, sans-serif"))
    )
    fig.update_xaxes(showgrid=False, linecolor="#DED7CA", tickfont=dict(color="#68645C"))
    fig.update_yaxes(gridcolor="#ECE7DD", zeroline=False, tickfont=dict(color="#68645C"))
    return fig

def rupiah(v):
    if pd.isna(v):
        return "-"
    return f"Rp {v:,.0f}".replace(",", ".")

def make_map_data(data):
    map_df = data.groupby("kabupaten", as_index=False).agg(
        produksi_kw=("produksi_kw", "sum"),
        harga_produsen=("harga_produsen_per_kg", "mean"),
        harga_konsumen=("harga_konsumen_per_kg", "mean"),
        jumlah_data=("kode_cabai", "count")
    )
    map_df["lat"] = map_df["kabupaten"].map(lambda x: LOKASI_SUMUT.get(x, (None, None))[0])
    map_df["lon"] = map_df["kabupaten"].map(lambda x: LOKASI_SUMUT.get(x, (None, None))[1])
    return map_df.dropna(subset=["lat", "lon"])

def build_sumut_map(map_df, value_col="produksi_kw", height=420):
    if map_df.empty:
        return None
    values = pd.to_numeric(map_df[value_col], errors="coerce").fillna(0)
    max_value = float(values.max()) if len(values) else 0
    sizes = 12 + ((values / max_value) * 18 if max_value > 0 else 0)
    hover_text = []
    for _, row in map_df.iterrows():
        hover_text.append(
            f"<b>{row['kabupaten']}</b><br>"
            f"Produksi: {row['produksi_kw']:,.2f} kw<br>"
            f"Harga produsen: {rupiah(row['harga_produsen'])}<br>"
            f"Harga konsumen: {rupiah(row['harga_konsumen'])}<br>"
            f"Jumlah data: {int(row['jumlah_data'])}"
        )
    fig = go.Figure(go.Scattergeo(
        lon=map_df["lon"],
        lat=map_df["lat"],
        customdata=map_df["kabupaten"],
        hovertext=hover_text,
        hoverinfo="text",
        mode="markers+text",
        text=map_df["kabupaten"],
        textposition="top center",
        textfont=dict(size=8, color="#6A4D4F"),
        marker=dict(
            size=sizes,
            color=values,
            colorscale=[[0, "#F9D8CC"], [0.45, "#EA7E5E"], [1, "#B53A3E"]],
            opacity=.88,
            line=dict(color="#FFFDFC", width=1.6),
            colorbar=dict(title="Nilai")
        )
    ))
    fig.update_geos(
        scope="world",
        projection_type="mercator",
        fitbounds="locations",
        showland=True, landcolor="#F1EDE3",
        showocean=True, oceancolor="#E8EFF0",
        showlakes=True, lakecolor="#DCE8E5",
        showcountries=True, countrycolor="#C9C2B5",
        showcoastlines=True, coastlinecolor="#B8AA9E",
        bgcolor="rgba(0,0,0,0)"
    )
    fig.update_layout(height=height, margin=dict(l=6, r=6, t=8, b=6), paper_bgcolor="rgba(0,0,0,0)")
    return fig

if menu == "Dashboard Utama":
    total_production = filtered_df["produksi_kw"].sum(min_count=1)
    avg_producer = filtered_df["harga_produsen_per_kg"].mean()
    avg_consumer = filtered_df["harga_konsumen_per_kg"].mean()
    district_count = filtered_df["kabupaten"].nunique()

    st.markdown('<div class="section-title">🌟 Ringkasan utama</div>', unsafe_allow_html=True)
    st.markdown('<div class="section-caption">Ikhtisar data berdasarkan filter yang sedang dipilih.</div>', unsafe_allow_html=True)
    a,b,c,d = st.columns(4)
    def compact_number(value):
        if pd.isna(value):
            return "-"
        if abs(value) >= 1_000_000:
            return f"{value / 1_000_000:.2f} jt"
        if abs(value) >= 1_000:
            return f"{value / 1_000:.1f} rb"
        return f"{value:,.0f}".replace(",", ".")

    a.metric("Total Produksi", f"{compact_number(total_production)} kw")
    b.metric("Rata-rata Harga Produsen", rupiah(avg_producer))
    c.metric("Rata-rata Harga Konsumen", rupiah(avg_consumer))
    d.metric("Kabupaten/Kota Terpilih", f"{district_count}")

    c1, c2 = st.columns([1.15, .85], gap="large")
    production_by_commodity = filtered_df.groupby("komoditas", as_index=False)["produksi_kw"].sum()
    with c1:
        st.markdown('<div class="section-title">📊 Produksi per komoditas</div>', unsafe_allow_html=True)
        st.markdown('<div class="section-caption">Grafik batang dengan warna lebih kuat agar pembacaan lebih hidup.</div>', unsafe_allow_html=True)
        fig = px.bar(production_by_commodity, x="komoditas", y="produksi_kw", color="komoditas", text_auto=".2s",
                     color_discrete_sequence=CHART_COLORS,
                     labels={"komoditas":"Komoditas", "produksi_kw":"Produksi (kw)"})
        fig.update_traces(marker_line_color="#FFFDF8", marker_line_width=1.2,
                          textposition="outside", textfont=dict(color="#34312C", size=12))
        st.plotly_chart(style_figure(fig, 360), use_container_width=True, config={"displayModeBar": False})
    with c2:
        st.markdown('<div class="section-title">🍩 Komposisi produksi</div>', unsafe_allow_html=True)
        st.markdown('<div class="section-caption">Donut chart untuk menampilkan proporsi produksi tiap komoditas.</div>', unsafe_allow_html=True)
        fig_d = px.pie(production_by_commodity, names="komoditas", values="produksi_kw", hole=.60,
                       color="komoditas", color_discrete_sequence=CHART_COLORS)
        fig_d.update_traces(textinfo="percent+label", textposition="outside", marker=dict(line=dict(color="#FFFDFC", width=4)))
        fig_d.update_layout(showlegend=False, annotations=[dict(text="🌶️<br><b>Komoditas</b>", x=.5, y=.5, showarrow=False,
                                                                font=dict(size=14, color="#8A2C35", family="Poppins"))])
        st.plotly_chart(style_figure(fig_d, 360), use_container_width=True, config={"displayModeBar": False})

    st.markdown('<div class="section-title">📍 Peta persebaran wilayah</div>', unsafe_allow_html=True)
    st.markdown('<div class="section-caption">Titik menunjukkan perkiraan pusat kabupaten/kota. Ukuran titik mengikuti total produksi.</div>', unsafe_allow_html=True)
    map_df = make_map_data(filtered_df)
    if not map_df.empty:
        st.plotly_chart(build_sumut_map(map_df, "produksi_kw", 430), use_container_width=True, config={"displayModeBar": False})
    else:
        st.info("Belum ada wilayah yang dapat ditampilkan pada peta.")

    st.markdown('<div class="section-title">📈 Perkembangan produksi</div>', unsafe_allow_html=True)
    st.markdown('<div class="section-caption">Tren total produksi menurut tahun dan komoditas.</div>', unsafe_allow_html=True)
    trend = filtered_df.groupby(["tahun", "komoditas"], as_index=False)["produksi_kw"].sum()
    trend["tahun_label"] = trend["tahun"].astype("Int64").astype(str)
    fig_t = px.line(trend, x="tahun_label", y="produksi_kw", color="komoditas", markers=True, color_discrete_sequence=CHART_COLORS,
                    labels={"tahun_label":"Tahun", "produksi_kw":"Produksi (kw)", "komoditas":"Komoditas"})
    fig_t.update_traces(line_width=3.6, marker_size=9)
    st.plotly_chart(style_figure(fig_t, 350), use_container_width=True, config={"displayModeBar": False})

elif menu == "Statistik Produksi":
    st.markdown('<div class="section-title">🌶️ Analisis produksi cabai</div>', unsafe_allow_html=True)
    st.markdown('<div class="section-caption">Bandingkan produksi berdasarkan waktu, komoditas, dan wilayah.</div>', unsafe_allow_html=True)
    prod_trend = filtered_df.groupby(["tahun", "komoditas"], as_index=False)["produksi_kw"].sum()
    prod_trend["tahun_label"] = prod_trend["tahun"].astype("Int64").astype(str)
    fig1 = px.line(prod_trend, x="tahun_label", y="produksi_kw", color="komoditas", markers=True,
                   color_discrete_sequence=CHART_COLORS, title="Perkembangan produksi cabai",
                   labels={"produksi_kw":"Produksi (kw)", "tahun":"Tahun", "komoditas":"Komoditas"})
    fig1.update_traces(line_width=3.6, marker_size=9)
    st.plotly_chart(style_figure(fig1, 390), use_container_width=True)
    prod_district = filtered_df.groupby(["kabupaten", "komoditas"], as_index=False)["produksi_kw"].sum()
    fig2 = px.bar(prod_district, x="kabupaten", y="produksi_kw", color="komoditas", barmode="group",
                  color_discrete_sequence=CHART_COLORS, title="Produksi berdasarkan kabupaten/kota",
                  labels={"kabupaten":"Kabupaten/Kota", "produksi_kw":"Produksi (kw)", "komoditas":"Komoditas"})
    fig2.update_traces(marker_line_color="#FFFDF8", marker_line_width=1.1)
    fig2.update_layout(xaxis_tickangle=-35)
    st.plotly_chart(style_figure(fig2, 460), use_container_width=True)

elif menu == "Statistik Harga":
    st.markdown('<div class="section-title">💰 Analisis harga cabai</div>', unsafe_allow_html=True)
    st.markdown('<div class="section-caption">Pantau pergerakan harga produsen dan konsumen pada wilayah terpilih.</div>', unsafe_allow_html=True)
    price_type = st.selectbox("Pilih jenis harga", ["Harga Produsen", "Harga Konsumen"])
    price_col = "harga_produsen_per_kg" if price_type == "Harga Produsen" else "harga_konsumen_per_kg"
    ra, rb = st.columns([1.15, .85], gap="large")
    yearly_price = filtered_df.groupby(["tahun", "komoditas"], as_index=False)[price_col].mean()
    with ra:
        fig1 = px.line(yearly_price, x="tahun", y=price_col, color="komoditas", markers=True,
                       color_discrete_sequence=CHART_COLORS, title=f"Perkembangan {price_type.lower()}",
                       labels={"tahun":"Tahun", price_col:"Harga (Rp/kg)", "komoditas":"Komoditas"})
        fig1.update_traces(line_width=3.6, marker_size=9)
        st.plotly_chart(style_figure(fig1, 370), use_container_width=True)
    with rb:
        donut_df = filtered_df.groupby("komoditas", as_index=False)[price_col].mean()
        figd = px.pie(donut_df, names="komoditas", values=price_col, hole=.58, color="komoditas", color_discrete_sequence=CHART_COLORS)
        figd.update_traces(textposition="outside", textinfo="percent+label", marker=dict(line=dict(color="#FFFDFC", width=4)))
        figd.update_layout(showlegend=False, title="Komposisi rata-rata harga")
        st.plotly_chart(style_figure(figd, 370), use_container_width=True)
    district_price = filtered_df.groupby(["kabupaten", "komoditas"], as_index=False)[price_col].mean()
    fig2 = px.bar(district_price, x="kabupaten", y=price_col, color="komoditas", barmode="group",
                  color_discrete_sequence=CHART_COLORS, title=f"Perbandingan {price_type.lower()} per kabupaten/kota",
                  labels={"kabupaten":"Kabupaten/Kota", price_col:"Harga (Rp/kg)", "komoditas":"Komoditas"})
    fig2.update_traces(marker_line_color="#FFFDF8", marker_line_width=1.1)
    fig2.update_layout(xaxis_tickangle=-35)
    st.plotly_chart(style_figure(fig2, 450), use_container_width=True)

elif menu == "Peta Persebaran":
    st.markdown('<div class="section-title">📍 Peta persebaran cabai Sumatera Utara</div>', unsafe_allow_html=True)
    st.markdown('<div class="section-caption">Pilih indikator untuk menyoroti perbedaan antarwilayah.</div>', unsafe_allow_html=True)
    indicator = st.selectbox("Pilih indikator peta", ["Produksi (kw)", "Harga produsen (Rp/kg)", "Harga konsumen (Rp/kg)"])
    value_col = {"Produksi (kw)": "produksi_kw", "Harga produsen (Rp/kg)": "harga_produsen", "Harga konsumen (Rp/kg)": "harga_konsumen"}[indicator]
    map_df = make_map_data(filtered_df)
    if not map_df.empty:
        st.plotly_chart(build_sumut_map(map_df, value_col, 620), use_container_width=True, config={"displayModeBar": False})
        st.caption("Catatan: titik menunjukkan perkiraan pusat wilayah kabupaten/kota, bukan batas administrasi resmi.")
    else:
        st.info("Tidak ada data lokasi yang dapat ditampilkan.")

elif menu == "Data Cabai":
    st.markdown('<div class="section-title">🗂️ Tabel data cabai</div>', unsafe_allow_html=True)
    st.markdown('<div class="section-caption">Telusuri dan unduh data sesuai filter yang dipilih.</div>', unsafe_allow_html=True)
    search = st.text_input("Cari kode, kabupaten, atau komoditas", placeholder="Contoh: Karo / Cabai Rawit / CR_22")
    table_df = filtered_df.copy()
    if search:
        mask = (
            table_df["kode_cabai"].astype(str).str.contains(search, case=False, na=False)
            | table_df["kabupaten"].astype(str).str.contains(search, case=False, na=False)
            | table_df["komoditas"].astype(str).str.contains(search, case=False, na=False)
        )
        table_df = table_df[mask]
    display_df = table_df[["kode_cabai", "tahun", "kabupaten", "komoditas", "produksi_kw", "harga_produsen_per_kg", "harga_konsumen_per_kg"]].copy()
    display_df.columns = ["Kode Cabai", "Tahun", "Kabupaten/Kota", "Komoditas", "Produksi (kw)", "Harga Produsen (Rp/kg)", "Harga Konsumen (Rp/kg)"]
    st.caption(f"{len(display_df):,} baris data ditemukan")
    st.dataframe(
        display_df, use_container_width=True, hide_index=True, height=530,
        column_config={
            "Produksi (kw)": st.column_config.NumberColumn(format="%.2f"),
            "Harga Produsen (Rp/kg)": st.column_config.NumberColumn(format="Rp %d"),
            "Harga Konsumen (Rp/kg)": st.column_config.NumberColumn(format="Rp %d"),
        }
    )
    csv = display_df.to_csv(index=False).encode("utf-8-sig")
    st.download_button("⬇️ Unduh data CSV", data=csv, file_name="data_cabai_sumatera_utara.csv", mime="text/csv", type="primary")

st.markdown("---")
st.markdown(
    "<div style='display:flex;justify-content:space-between;gap:12px;flex-wrap:wrap;color:#77756D;font-size:.76rem'>"
    "<span><b style='color:#8E2931'>SIMONICA-SU</b> · Sistem Monitoring Cabai Sumatera Utara</span>"
    "<span>Dashboard visual • Database pusat Neon • Sinkronisasi otomatis aktif</span>"
    "</div>",
    unsafe_allow_html=True
)
