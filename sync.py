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
@import url('https://fonts.googleapis.com/css2?family=Poppins:wght@400;500;600;700;800&display=swap');
:root{
    --bg: #FFF2ED;
    --paper: #FFFDFC;
    --line: #F0D6CC;
    --text: #1F1B1B;
    --muted: #6D6664;
}
html, body, [class*="css"] {
    font-family: 'Poppins', sans-serif;
    color: var(--text);
}
.stApp {
    background:
        radial-gradient(circle at 90% 8%, rgba(255,255,255,0.55) 0%, rgba(255,255,255,0) 24%),
        radial-gradient(circle at 15% 10%, rgba(217,79,69,0.08) 0%, rgba(217,79,69,0) 28%),
        linear-gradient(180deg, #FFF4EE 0%, #FFEFE8 100%);
}
[data-testid="stHeader"] { background: rgba(255,242,237,0.92); }
.block-container { padding-top: 1.4rem; padding-bottom: 2.4rem; max-width: 1500px; }
section[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #8D2933 0%, #B23B41 55%, #C94D47 100%);
    border-right: 1px solid rgba(255,255,255,0.18);
}
section[data-testid="stSidebar"] * { color: #FFF7F3 !important; }
section[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p,
section[data-testid="stSidebar"] [data-testid="stCaptionContainer"] { color: #FFE6DC !important; }
section[data-testid="stSidebar"] hr { border-color: rgba(255,255,255,0.22); }
section[data-testid="stSidebar"] [data-baseweb="select"] > div {
    background: rgba(255,255,255,0.95) !important;
    border: 1px solid #F3D1C5 !important;
    border-radius: 12px !important;
}
section[data-testid="stSidebar"] [data-baseweb="select"] * { color: #39292A !important; }
section[data-testid="stSidebar"] [data-testid="stMultiSelect"] [data-baseweb="tag"] {
    background: #FDE7DD !important;
    border: 1px solid #F1C5B8 !important;
    border-radius: 9px !important;
}
section[data-testid="stSidebar"] [data-testid="stMultiSelect"] [data-baseweb="tag"] * { color: #7A3137 !important; }
section[data-testid="stSidebar"] .stButton button {
    background: rgba(255,255,255,0.12) !important;
    border: 1px solid rgba(255,255,255,0.38) !important;
    color: #FFF7F3 !important;
    border-radius: 12px !important;
    font-weight: 700 !important;
}
.brand-wrap { display:flex; align-items:center; gap:12px; margin:.3rem 0 1rem 0; }
.brand-logo {
    width:52px; height:52px; border-radius:16px;
    background: linear-gradient(135deg, #FFF9F5 0%, #FFD8C9 100%);
    display:flex; align-items:center; justify-content:center; font-size:28px;
    box-shadow: 0 8px 18px rgba(89,14,21,.20);
}
.brand-main { font-size:1.18rem; font-weight:800; color:#FFFFFF; }
.brand-sub { font-size:.72rem; line-height:1.35; color:#FFE7DE; }
.side-label { margin-top:.35rem; color:#FFE1D4; font-size:.71rem; font-weight:800; text-transform:uppercase; letter-spacing:.11em; }

.hero {
    position: relative; overflow:hidden;
    background: linear-gradient(135deg, rgba(255,255,255,0.98) 0%, rgba(255,247,242,0.98) 52%, rgba(254,235,227,0.98) 100%);
    border: 1px solid #F2D6CB; border-radius:26px; padding:1.55rem 1.7rem 1.6rem 1.7rem;
    box-shadow: 0 18px 35px rgba(176,59,65,0.10), 0 4px 12px rgba(176,59,65,0.05); margin-bottom:1.1rem;
}
.hero:before {
    content:""; position:absolute; right:-35px; top:-25px; width:250px; height:250px; border-radius:50%;
    background: radial-gradient(circle, rgba(217,79,69,0.22) 0%, rgba(217,79,69,0.08) 40%, rgba(217,79,69,0.00) 70%);
    filter: blur(10px);
}
.hero:after {
    content:""; position:absolute; right:60px; bottom:-45px; width:180px; height:180px; border-radius:50%;
    background: radial-gradient(circle, rgba(90,154,86,0.18) 0%, rgba(90,154,86,0.06) 45%, rgba(90,154,86,0.00) 75%);
    filter: blur(12px);
}
.hero-grid { display:grid; grid-template-columns:1.4fr .85fr; gap:16px; align-items:center; position:relative; z-index:2; }
.hero-kicker { color:#A54545; font-size:.73rem; font-weight:800; letter-spacing:.12em; text-transform:uppercase; }
.hero h1 { margin:.15rem 0 0 0; font-size:2.55rem; line-height:1.05; color:#8E2E36; font-weight:800; }
.hero h3 { margin:.28rem 0 .6rem 0; font-size:1.04rem; color:#2A2323; font-weight:700; }
.hero p { margin:0; color:#68615F; line-height:1.65; font-size:.92rem; max-width:850px; }
.hero-badges { display:flex; flex-wrap:wrap; gap:10px; margin-top:.95rem; }
.hero-badge {
    background: rgba(255,255,255,0.76); border:1px solid #F0D6CC; border-radius:999px; padding:.42rem .78rem;
    font-size:.76rem; font-weight:600; color:#6C5652; box-shadow:0 5px 12px rgba(176,59,65,0.05);
}
.hero-art { position:relative; min-height:165px; }
.blob { position:absolute; border-radius:50%; filter:blur(18px); }
.blob.one { width:150px; height:150px; right:28px; top:6px; background:rgba(217,79,69,.22); }
.blob.two { width:120px; height:120px; right:90px; top:60px; background:rgba(240,181,77,.22); }
.blob.three { width:115px; height:115px; right:10px; top:80px; background:rgba(90,154,86,.20); }
.chili-float { position:absolute; font-size:3.4rem; opacity:.88; text-shadow:0 12px 18px rgba(142,46,54,.18); }
.chili-1 { right:120px; top:8px; transform:rotate(-18deg); }
.chili-2 { right:28px; top:42px; transform:rotate(14deg); font-size:3.1rem; }
.chili-3 { right:138px; top:98px; transform:rotate(20deg); font-size:2.5rem; }

.section-title { color:#271F1F; font-size:1.14rem; font-weight:800; margin:.28rem 0 .12rem 0; }
.section-caption { color:var(--muted); font-size:.82rem; margin-bottom:.82rem; }

div[data-testid="stMetric"] {
    background: linear-gradient(180deg, #FFFDFC 0%, #FFF8F4 100%);
    border: 1px solid #F2DBD1; border-radius:18px; padding:16px 16px;
    box-shadow:0 12px 22px rgba(176,59,65,0.06), 0 4px 8px rgba(176,59,65,0.03);
    position:relative;
}
div[data-testid="stMetric"]:before {
    content:""; position:absolute; top:0; left:0; width:100%; height:6px; border-radius:18px 18px 0 0;
    background: linear-gradient(90deg, #D94F45 0%, #F0B54D 48%, #6BAE63 100%);
}
div[data-testid="stMetricLabel"] { color:#706866; font-weight:700; }
div[data-testid="stMetricValue"] { color:#8A2C35; font-weight:800; }

div[data-testid="stPlotlyChart"] {
    background: linear-gradient(180deg, #FFFDFC 0%, #FFF7F2 100%);
    border: 1px solid #F0D8CF; border-radius:18px; padding:8px 8px 4px 8px;
    box-shadow:0 12px 24px rgba(176,59,65,0.055), 0 4px 8px rgba(176,59,65,0.03);
}
div[data-testid="stDataFrame"] {
    background:#FFFDFC; border:1px solid #F0D8CF; border-radius:16px; overflow:hidden;
    box-shadow:0 10px 20px rgba(176,59,65,0.05);
}
.stButton button, .stDownloadButton button { border-radius:12px; font-weight:700; }
.stButton button[kind="primary"], .stDownloadButton button[kind="primary"] {
    background: linear-gradient(90deg, #9D3138 0%, #C64C45 100%);
    border:none; color:white;
}
div[data-testid="stAlert"] { border-radius:14px; }
footer {visibility:hidden;}
#MainMenu {visibility:hidden;}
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
            <div class="blob one"></div>
            <div class="blob two"></div>
            <div class="blob three"></div>
            <div class="chili-float chili-1">🌶️</div>
            <div class="chili-float chili-2">🌶️</div>
            <div class="chili-float chili-3">🌶️</div>
        </div>
    </div>
</div>
""", unsafe_allow_html=True)

l1, l2 = st.columns([4,1])
with l1:
    st.markdown(f"**{menu}**")
    st.caption(f"Menampilkan {len(filtered_df):,} baris data • {len(selected_years)} tahun • {len(selected_districts)} wilayah terpilih")
with l2:
    st.markdown("<div style='text-align:right;color:#6D6664;font-size:.76rem;padding-top:.2rem'>Cache tampilan<br><b>5 menit</b></div>", unsafe_allow_html=True)

CHART_COLORS = ["#D94F45", "#6BAE63", "#F0B54D", "#C67E4B", "#A35F64"]

def style_figure(fig, height=360):
    fig.update_layout(
        height=height,
        template="plotly_white",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(255,255,255,0)",
        font=dict(family="Poppins, sans-serif", color="#2C2625", size=12),
        margin=dict(l=18, r=18, t=52, b=28),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
        title=dict(font=dict(size=15, color="#2A2323"))
    )
    fig.update_xaxes(showgrid=False, linecolor="#EED7CF")
    fig.update_yaxes(gridcolor="#F5E2DB", zeroline=False)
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
        scope="asia",
        projection_type="mercator",
        projection_scale=5.8,
        center=dict(lat=2.1, lon=98.8),
        lataxis=dict(range=[-1.5, 5.5], showgrid=True, gridcolor="#EAD6CE"),
        lonaxis=dict(range=[96.3, 101.5], showgrid=True, gridcolor="#EAD6CE"),
        showland=True, landcolor="#FDE8DF",
        showocean=True, oceancolor="#FBF5F2",
        showlakes=True, lakecolor="#E9F0EF",
        showcountries=True, countrycolor="#DFBEB3",
        showcoastlines=True, coastlinecolor="#CFA79C",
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
    a.metric("🌾 Total Produksi", f"{total_production:,.2f} kw" if pd.notna(total_production) else "-")
    b.metric("💰 Harga Produsen", rupiah(avg_producer))
    c.metric("🛒 Harga Konsumen", rupiah(avg_consumer))
    d.metric("📍 Kabupaten/Kota", f"{district_count}")

    c1, c2 = st.columns([1.15, .85], gap="large")
    production_by_commodity = filtered_df.groupby("komoditas", as_index=False)["produksi_kw"].sum()
    with c1:
        st.markdown('<div class="section-title">📊 Produksi per komoditas</div>', unsafe_allow_html=True)
        st.markdown('<div class="section-caption">Grafik batang dengan warna lebih kuat agar pembacaan lebih hidup.</div>', unsafe_allow_html=True)
        fig = px.bar(production_by_commodity, x="komoditas", y="produksi_kw", color="komoditas", text_auto=".2s",
                     color_discrete_sequence=CHART_COLORS,
                     labels={"komoditas":"Komoditas", "produksi_kw":"Produksi (kw)"})
        fig.update_traces(marker_line_color="#A53D41", marker_line_width=1.4, textposition="outside")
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
    fig_t = px.line(trend, x="tahun", y="produksi_kw", color="komoditas", markers=True, color_discrete_sequence=CHART_COLORS,
                    labels={"tahun":"Tahun", "produksi_kw":"Produksi (kw)", "komoditas":"Komoditas"})
    fig_t.update_traces(line_width=3.6, marker_size=9)
    st.plotly_chart(style_figure(fig_t, 350), use_container_width=True, config={"displayModeBar": False})

elif menu == "Statistik Produksi":
    st.markdown('<div class="section-title">🌶️ Analisis produksi cabai</div>', unsafe_allow_html=True)
    st.markdown('<div class="section-caption">Bandingkan produksi berdasarkan waktu, komoditas, dan wilayah.</div>', unsafe_allow_html=True)
    prod_trend = filtered_df.groupby(["tahun", "komoditas"], as_index=False)["produksi_kw"].sum()
    fig1 = px.line(prod_trend, x="tahun", y="produksi_kw", color="komoditas", markers=True,
                   color_discrete_sequence=CHART_COLORS, title="Perkembangan produksi cabai",
                   labels={"produksi_kw":"Produksi (kw)", "tahun":"Tahun", "komoditas":"Komoditas"})
    fig1.update_traces(line_width=3.6, marker_size=9)
    st.plotly_chart(style_figure(fig1, 390), use_container_width=True)
    prod_district = filtered_df.groupby(["kabupaten", "komoditas"], as_index=False)["produksi_kw"].sum()
    fig2 = px.bar(prod_district, x="kabupaten", y="produksi_kw", color="komoditas", barmode="group",
                  color_discrete_sequence=CHART_COLORS, title="Produksi berdasarkan kabupaten/kota",
                  labels={"kabupaten":"Kabupaten/Kota", "produksi_kw":"Produksi (kw)", "komoditas":"Komoditas"})
    fig2.update_traces(marker_line_color="#A53D41", marker_line_width=1.2)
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
    fig2.update_traces(marker_line_color="#A53D41", marker_line_width=1.2)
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
    "<div style='display:flex;justify-content:space-between;gap:12px;flex-wrap:wrap;color:#6D6664;font-size:.76rem'>"
    "<span><b style='color:#9A3138'>SIMONICA-SU</b> · Sistem Monitoring Cabai Sumatera Utara</span>"
    "<span>Dashboard visual • Database pusat Neon • Sinkronisasi otomatis aktif</span>"
    "</div>",
    unsafe_allow_html=True
)
