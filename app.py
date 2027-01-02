import streamlit as st
import pandas as pd
import numpy as np
import re
import plotly.graph_objects as go

# ---------------------------------------------------------
# 1. ตั้งค่าหน้าเว็บ (Page Config) & ระบบสลับธีม กลางวัน/กลางคืน
# ---------------------------------------------------------
st.set_page_config(
    page_title="The Rise of Thai BL - Analytics Dashboard",
    page_icon="🎬",
    layout="wide"
)

if 'dark_mode' not in st.session_state:
    st.session_state.dark_mode = False

# กำหนดชุดสีตามธีมของไฟล์นำเสนอ (โทนแดงคริมสัน - ครีม/ดำสไตล์โรงภาพยนตร์)
if st.session_state.dark_mode:
    theme = {
        "bg_app": "#0F0C0D",
        "bg_card": "#1A1416",
        "bg_card_alt": "#241B1E",
        "border": "#3B262B",
        "text_main": "#FAF7F2",
        "text_sub": "#C4B5B8",
        "accent": "#EF4444",          # แดงคริมสันสว่างสำหรับ Dark Mode
        "accent_dark": "#991B1B",
        "accent_soft": "#2F1518",
        "accent_gold": "#E5B85B",
        "badge_bg": "#2F1B1F",
        "badge_text": "#FCA5A5",
        "plot_bg": "#1A1416",
        "grid_color": "#2E2225",
        "font_color": "#FAF7F2",
        "bar_primary": "#E11D48",
        "line_trend": "#FCA5A5",
        "ch_online": "#EF4444",
        "ch_tv": "#60A5FA",
        "shadow": "0 4px 16px rgba(0, 0, 0, 0.45)",
    }
else:
    theme = {
        "bg_app": "#FAF7F2",          # ครีมอุ่นตามพื้นหลังสไลด์
        "bg_card": "#FFFFFF",
        "bg_card_alt": "#FFF8F6",
        "border": "#E9DDD9",
        "text_main": "#1F1416",
        "text_sub": "#6E5A5E",
        "accent": "#C81E1E",          # แดงคริมสันตามแถบฟิล์มในสไลด์
        "accent_dark": "#7F1D1D",
        "accent_soft": "#FEE2E2",
        "accent_gold": "#C89B3C",
        "badge_bg": "#FEE2E2",
        "badge_text": "#991B1B",
        "plot_bg": "#FFFFFF",
        "grid_color": "#F1E8E6",
        "font_color": "#1F1416",
        "bar_primary": "#DC2626",
        "line_trend": "#7F1D1D",
        "ch_online": "#C81E1E",
        "ch_tv": "#2B4C7E",
        "shadow": "0 2px 12px rgba(127, 29, 29, 0.06)",
    }

st.markdown(f"""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Sarabun:wght@400;500;600;700;800&display=swap');

    /* พื้นหลังหลัก */
    .stApp {{
        background-color: {theme['bg_app']};
        color: {theme['text_main']};
        font-family: 'Sarabun', sans-serif;
    }}
    /* ปรับสีข้อความมาตรฐานของ Streamlit */
    .stApp p, .stApp label, .stApp span, .stApp h1, .stApp h2, .stApp h3, .stMarkdown {{
        color: {theme['text_main']};
    }}
    /* กรอบ st.container(border=True) */
    [data-testid="stVerticalBlockBorderWrapper"] {{
        background-color: {theme['bg_card']} !important;
        border: 1px solid {theme['border']} !important;
        border-radius: 16px !important;
        box-shadow: {theme['shadow']} !important;
    }}
    /* แถบตกแต่งหัวเรื่องสไตล์ฟิล์มสีแดง */
    .hero-banner {{
        background: linear-gradient(120deg, {theme['accent_dark']} 0%, {theme['accent']} 100%);
        border-radius: 16px;
        padding: 18px 24px;
        margin-bottom: 14px;
        box-shadow: {theme['shadow']};
        border: 1px solid rgba(255,255,255,0.08);
    }}
    .hero-title {{
        margin: 0;
        font-size: 30px;
        color: #FFFFFF !important;
        font-weight: 800;
        letter-spacing: 0.3px;
    }}
    .hero-subtitle {{
        margin: 4px 0 0 0;
        color: #FDE8E8 !important;
        font-size: 14px;
    }}
    .hero-badge {{
        display: inline-block;
        padding: 3px 11px;
        border-radius: 14px;
        font-size: 12px;
        font-weight: 700;
        background-color: rgba(255, 255, 255, 0.18);
        color: #FFFFFF !important;
        border: 1px solid rgba(255, 255, 255, 0.35);
    }}
    /* การ์ด KPI */
    .kpi-card {{
        background-color: {theme['bg_card']};
        border-radius: 14px;
        padding: 16px 18px;
        box-shadow: {theme['shadow']};
        border: 1px solid {theme['border']};
        height: 100%;
    }}
    .kpi-title {{ font-size: 13px; color: {theme['text_sub']}; font-weight: 600; margin-bottom: 6px; }}
    .kpi-value {{ font-size: 27px; color: {theme['text_main']}; font-weight: 800; line-height: 1.2; }}
    .kpi-unit {{ font-size: 14px; color: {theme['text_sub']}; font-weight: 500; }}
    .kpi-sub {{ font-size: 12px; margin-top: 6px; font-weight: 600; }}
    /* ป้าย Badge */
    .badge {{
        display: inline-block;
        padding: 3px 10px;
        border-radius: 12px;
        font-size: 12px;
        font-weight: 600;
        background-color: {theme['badge_bg']};
        color: {theme['badge_text']} !important;
    }}
    .chart-header {{
        display: flex;
        justify-content: space-between;
        align-items: flex-start;
        margin-bottom: 8px;
    }}
    .chart-title {{ font-size: 16px; font-weight: 700; color: {theme['text_main']} !important; margin: 0; }}
    .chart-subtitle {{ font-size: 12px; color: {theme['text_sub']} !important; margin: 2px 0 0 0; }}
    /* ปรับ Selectbox และ Button ให้เข้าธีม */
    div[data-baseweb="select"] > div {{
        background-color: {theme['bg_card_alt']} !important;
        border-color: {theme['border']} !important;
        color: {theme['text_main']} !important;
    }}
    .block-container {{ padding-top: 1.5rem; padding-bottom: 2rem; }}
    /* เส้นคั่นแท็บ */
    .stTabs [data-baseweb="tab"] {{
        color: {theme['text_sub']};
        font-weight: 600;
    }}
    .stTabs [aria-selected="true"] {{
        color: {theme['accent']} !important;
        border-bottom-color: {theme['accent']} !important;
    }}
</style>
""", unsafe_allow_html=True)

# ---------------------------------------------------------
# 2. ฟังก์ชันโหลดและเตรียมข้อมูล (Data Preparation)
# ---------------------------------------------------------
def parse_range_to_mean(val):
    if pd.isna(val):
        return np.nan
    s = str(val).replace(',', '').replace('~', '').replace('+', '')
    nums = [float(x) for x in re.findall(r'\d+\.?\d*', s)]
    if len(nums) >= 2:
        return (nums[0] + nums[1]) / 2
    elif len(nums) == 1:
        return nums[0]
    return np.nan

@st.cache_data
def load_and_clean_data(file_path='thaibl_dataset.xlsx'):
    xls = pd.ExcelFile(file_path)
    df_series  = pd.read_excel(xls, sheet_name='Series_Count')
    df_studio  = pd.read_excel(xls, sheet_name='Studios')
    df_channel = pd.read_excel(xls, sheet_name='Channels')
    df_pop     = pd.read_excel(xls, sheet_name='Popularity')
    df_viewers = pd.read_excel(xls, sheet_name='Viewership')

    for df in [df_series, df_studio, df_channel, df_pop, df_viewers]:
        df.columns = df.columns.str.replace('\n', '').str.strip()
        df.drop_duplicates(inplace=True)

    df_series['จำนวนเรื่อง_เฉลี่ย'] = df_series['จำนวนเรื่อง'].apply(parse_range_to_mean)
    df_studio['จำนวนเรื่องสะสม'] = pd.to_numeric(df_studio['จำนวนเรื่องสะสม'], errors='coerce')
    df_channel['จำนวนเรื่อง_ตัวเลข'] = df_channel['จำนวนเรื่องที่ฉาย (ช่วง 10 ปีแรก)'].apply(parse_range_to_mean)
    df_pop['MDL_Score_Avg'] = df_pop['คะแนนรีวิวเฉลี่ยบน MDL (เต็ม 10)'].apply(parse_range_to_mean)
    df_viewers['Watchers_Avg'] = df_viewers['จำนวน Watchers เฉลี่ย(บัญชี)'].apply(parse_range_to_mean)

    return df_series, df_studio, df_channel, df_pop, df_viewers

try:
    df_series, df_studio, df_channel, df_pop, df_viewers = load_and_clean_data()
except FileNotFoundError:
    st.error("❌ ไม่พบไฟล์ `thaibl_dataset.xlsx` กรุณาวางไฟล์ไว้ในโฟลเดอร์เดียวกับ `app.py`")
    st.stop()

# ---------------------------------------------------------
# 3. ฟังก์ชันกำหนดสีประจำค่ายผู้ผลิต
# ---------------------------------------------------------
def get_studio_color(name):
    name_upper = str(name).upper()
    if 'GMMTV' in name_upper: return '#4A6FA5'
    elif 'WABI SABI' in name_upper: return '#8E7AB5'
    elif 'STAR HUNTER' in name_upper: return '#E2C068'
    elif 'COPY A' in name_upper: return '#5C6169'
    elif 'ME MIND' in name_upper: return '#9D5C63'
    elif 'MFLOW' in name_upper: return '#E5989B'
    elif 'MANDEE' in name_upper or 'DOMUNDI' in name_upper: return '#E08E6D'
    elif 'IDOL FACTORY' in name_upper: return '#8D99AE'
    elif 'BE ON CLOUD' in name_upper or 'CHANGE' in name_upper: return '#9C7A65'
    elif 'NADAO' in name_upper: return '#6B8CC7'
    else: return '#94A3B8'

# ---------------------------------------------------------
# 4. คำนวณแบบจำลองพยากรณ์ Linear Regression (2027-2028)
# ---------------------------------------------------------
df_reg = df_series.dropna(subset=['ปี (ค.ศ.)', 'จำนวนเรื่อง_เฉลี่ย']).sort_values('ปี (ค.ศ.)')
x_all = df_reg['ปี (ค.ศ.)'].values
y_all = df_reg['จำนวนเรื่อง_เฉลี่ย'].values

slope, intercept = np.polyfit(x_all, y_all, 1)
y_pred_train = slope * x_all + intercept
ss_res = np.sum((y_all - y_pred_train) ** 2)
ss_tot = np.sum((y_all - np.mean(y_all)) ** 2)
r2_score = 1 - (ss_res / ss_tot) if ss_tot != 0 else 0

pred_2027 = round(slope * 2027 + intercept)
pred_2028 = round(slope * 2028 + intercept)
last_year_val = y_all[-1] if len(y_all) > 0 else 1
pct_change_2027 = ((pred_2027 - last_year_val) / last_year_val) * 100

# ---------------------------------------------------------
# 5. ส่วนหัวของเว็บ (Header) & ปุ่มสลับโหมด กลางวัน/กลางคืน
# ---------------------------------------------------------
all_years = sorted(df_series['ปี (ค.ศ.)'].dropna().astype(int).unique().tolist())

if 'start_year' not in st.session_state:
    st.session_state.start_year = all_years[0]
if 'end_year' not in st.session_state:
    st.session_state.end_year = all_years[-1]
if 'ch_type' not in st.session_state:
    st.session_state.ch_type = "ทั้งหมด (ออนไลน์ & ทีวีดิจิทัล)"
if 'top_n' not in st.session_state:
    st.session_state.top_n = "แสดงทั้งหมด 10 อันดับแรก"

def reset_filters():
    st.session_state.start_year = all_years[0]
    st.session_state.end_year = all_years[-1]
    st.session_state.ch_type = "ทั้งหมด (ออนไลน์ & ทีวีดิจิทัล)"
    st.session_state.top_n = "แสดงทั้งหมด 10 อันดับแรก"

def toggle_theme():
    st.session_state.dark_mode = not st.session_state.dark_mode

# Hero Banner โทนแดงคริมสัน
st.markdown(f"""
    <div class="hero-banner">
        <div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:10px;">
            <div>
                <div style="display:flex; align-items:center; gap:10px;">
                    <span style="font-size:30px;">🎬</span>
                    <h1 class="hero-title">The Rise of Thai BL</h1>
                    <span class="hero-badge">{all_years[0]}–2028 Analytics</span>
                </div>
                <p class="hero-subtitle">
                    แดชบอร์ดวิเคราะห์การเติบโตของอุตสาหกรรมซีรีส์วายไทย 5 มิติ และแบบจำลองพยากรณ์อนาคต
                </p>
            </div>
            <div style="text-align:right; color:#FDE8E8; font-size:12px;">
                <span class="hero-badge">การเติบโตของซีรีส์วายไทย</span>
            </div>
        </div>
    </div>
""", unsafe_allow_html=True)

# แถบปุ่มควบคุมด้านขวา (โหมดกลางวัน/กลางคืน, รีเซ็ต, ดาวน์โหลด)
ctrl_spacer, ctrl_mode, ctrl_reset, ctrl_dl = st.columns([5.2, 1.5, 1.5, 1.8])
with ctrl_mode:
    mode_label = "🌙 โหมดกลางคืน" if not st.session_state.dark_mode else "☀️ โหมดกลางวัน"
    st.button(mode_label, on_click=toggle_theme, use_container_width=True)
with ctrl_reset:
    st.button("↺ รีเซ็ตตัวกรอง", on_click=reset_filters, use_container_width=True)
with ctrl_dl:
    csv_data = df_series.to_csv(index=False).encode('utf-8-sig')
    st.download_button(
        label="📥 ดาวน์โหลดข้อมูล (CSV)",
        data=csv_data,
        file_name="thaibl_series_data.csv",
        mime="text/csv",
        use_container_width=True,
        type="primary"
    )

# ---------------------------------------------------------
# 6. กล่องตัวกรองข้อมูลเชิงโต้ตอบ (Interactive Filters)
# ---------------------------------------------------------
with st.container(border=True):
    st.markdown(f"""
        <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:8px;">
            <span style="font-size:15px; font-weight:700; color:{theme['text_main']};">🎛️ ตัวกรองข้อมูลเชิงโต้ตอบ (Interactive Filters)</span>
            <span style="font-size:12px; color:{theme['text_sub']};">ปรับตัวเลือกเพื่ออัปเดต KPI และกราฟอัตโนมัติ</span>
        </div>
    """, unsafe_allow_html=True)
    f1, f2, f3, f4 = st.columns(4)
    with f1:
        start_y = st.selectbox("📅 ปีเริ่มต้น (Start Year)", all_years, format_func=lambda x: f"ปี ค.ศ. {x}", key="start_year")
    with f2:
        end_y = st.selectbox("📅 ปีสิ้นสุด (End Year)", all_years, format_func=lambda x: f"ปี ค.ศ. {x}", key="end_year")
    with f3:
        ch_type = st.selectbox(
            "📺 ประเภทช่องทางออกอากาศ",
            ["ทั้งหมด (ออนไลน์ & ทีวีดิจิทัล)", "ออนไลน์", "ทีวีดิจิทัล"],
            key="ch_type"
        )
    with f4:
        top_n_opt = st.selectbox(
            "🏢 อันดับค่ายผู้ผลิต (Top Studios)",
            ["แสดงทั้งหมด 10 อันดับแรก", "แสดง 5 อันดับแรก", "แสดง 15 อันดับแรก"],
            key="top_n"
        )

if start_y > end_y:
    start_y, end_y = end_y, start_y

# กรองข้อมูลตามตัวเลือก
df_series_filt = df_series[(df_series['ปี (ค.ศ.)'] >= start_y) & (df_series['ปี (ค.ศ.)'] <= end_y)].sort_values('ปี (ค.ศ.)')
df_pop_filt = df_pop[(df_pop['ปี (ค.ศ.)'] >= start_y) & (df_pop['ปี (ค.ศ.)'] <= end_y)].sort_values('ปี (ค.ศ.)')
df_view_filt = df_viewers[(df_viewers['ปี (ค.ศ.)'] >= start_y) & (df_viewers['ปี (ค.ศ.)'] <= end_y)].sort_values('ปี (ค.ศ.)')

n_limit = 5 if "5" in top_n_opt else (15 if "15" in top_n_opt else 10)
df_studio_filt = df_studio.sort_values('จำนวนเรื่องสะสม', ascending=False).head(n_limit).sort_values('จำนวนเรื่องสะสม', ascending=True)

df_ch_filt = df_channel.copy()
if ch_type != "ทั้งหมด (ออนไลน์ & ทีวีดิจิทัล)":
    df_ch_filt = df_ch_filt[df_ch_filt['ประเภทช่องทาง'].astype(str).str.contains(ch_type)]
df_ch_filt = df_ch_filt.sort_values('จำนวนเรื่อง_ตัวเลข', ascending=True).tail(10)

# ---------------------------------------------------------
# 7. แถวการ์ด KPI 5 ใบ
# ---------------------------------------------------------
total_series = df_series_filt['จำนวนเรื่อง_เฉลี่ย'].sum()
top_studio_row = df_studio.sort_values('จำนวนเรื่องสะสม', ascending=False).iloc[0]
max_pop_row = df_pop_filt.loc[df_pop_filt['MDL_Score_Avg'].idxmax()] if not df_pop_filt.empty and df_pop_filt['MDL_Score_Avg'].notna().any() else None
max_score_val = f"{max_pop_row['MDL_Score_Avg']:.2f}" if max_pop_row is not None else "N/A"
max_score_yr = int(max_pop_row['ปี (ค.ศ.)']) if max_pop_row is not None else "-"

k1, k2, k3, k4, k5 = st.columns(5)
with k1:
    st.markdown(f"""
        <div class="kpi-card" style="border-left: 5px solid {theme['accent']};">
            <div class="kpi-title">📊 จำนวนซีรีส์รวม (ช่วงปีที่เลือก)</div>
            <div class="kpi-value">{total_series:,.0f} <span class="kpi-unit">เรื่อง</span></div>
            <div class="kpi-sub" style="color:{theme['accent']};">▲ เติบโตเฉลี่ย +{slope:.2f} เรื่อง/ปี</div>
        </div>
    """, unsafe_allow_html=True)
with k2:
    st.markdown(f"""
        <div class="kpi-card" style="border-left: 5px solid #4A6FA5;">
            <div class="kpi-title">🏆 ค่ายผู้นำตลาดอันดับ 1</div>
            <div class="kpi-value">{top_studio_row['ค่ายผู้ผลิต']}</div>
            <div class="kpi-sub" style="color:#4A6FA5;">ครองส่วนแบ่งสูงสุด {int(top_studio_row['จำนวนเรื่องสะสม'])} เรื่องสะสม</div>
        </div>
    """, unsafe_allow_html=True)
with k3:
    st.markdown(f"""
        <div class="kpi-card" style="border-left: 5px solid #8E7AB5;">
            <div class="kpi-title">⭐ คะแนนรีวิวเฉลี่ยสูงสุด</div>
            <div class="kpi-value">{max_score_val} <span class="kpi-unit">/ 10</span></div>
            <div class="kpi-sub" style="color:#9E8BC7;">สูงสุดในปี ค.ศ. {max_score_yr} (MyDramaList)</div>
        </div>
    """, unsafe_allow_html=True)
with k4:
    st.markdown(f"""
        <div class="kpi-card" style="border-left: 5px solid {theme['accent_gold']};">
            <div class="kpi-title">🔮 ค่าพยากรณ์ปี 2027</div>
            <div class="kpi-value">{pred_2027:,} <span class="kpi-unit">เรื่อง</span></div>
            <div class="kpi-sub" style="color:{theme['accent_gold']};">เพิ่มขึ้น {pct_change_2027:+.1f}% จากปีล่าสุด</div>
        </div>
    """, unsafe_allow_html=True)
with k5:
    st.markdown(f"""
        <div class="kpi-card" style="border-left: 5px solid #E11D48;">
            <div class="kpi-title">🚀 ค่าพยากรณ์ปี 2028</div>
            <div class="kpi-value">{pred_2028:,} <span class="kpi-unit">เรื่อง</span></div>
            <div class="kpi-sub" style="color:#E11D48;">Linear Regression (R² = {r2_score:.4f})</div>
        </div>
    """, unsafe_allow_html=True)

st.write("")

# ฟังก์ชันช่วยตั้งค่า Layout กราฟ Plotly ให้เข้ากับธีมกลางวัน/กลางคืน
def apply_chart_theme(fig, height=300, t=20, r=12):
    fig.update_layout(
        height=height,
        margin=dict(l=10, r=r, t=t, b=10),
        plot_bgcolor=theme['plot_bg'],
        paper_bgcolor=theme['plot_bg'],
        font=dict(color=theme['font_color'], family='Sarabun, sans-serif'),
        legend=dict(
            orientation="h", yanchor="bottom", y=1.02, xanchor="center", x=0.5,
            font=dict(color=theme['font_color'])
        ),
        xaxis=dict(gridcolor=theme['grid_color'], zerolinecolor=theme['grid_color']),
        yaxis=dict(gridcolor=theme['grid_color'], zerolinecolor=theme['grid_color']),
    )
    return fig

# ---------------------------------------------------------
# 8. กราฟแถวที่ 1: มิติที่ 1 และ มิติที่ 2
# ---------------------------------------------------------
r1_c1, r1_c2 = st.columns(2)

with r1_c1:
    with st.container(border=True):
        st.markdown(f"""
            <div class="chart-header">
                <div>
                    <p class="chart-title">1. การเติบโตของจำนวนซีรีส์ Thai BL รายปี</p>
                    <p class="chart-subtitle">เปรียบเทียบปริมาณการผลิตและเส้นแนวโน้มการขยายตัว (ค.ศ. {start_y}–{end_y})</p>
                </div>
                <span class="badge">มิติที่ 1</span>
            </div>
        """, unsafe_allow_html=True)
        fig1 = go.Figure()
        fig1.add_trace(go.Bar(
            x=df_series_filt['ปี (ค.ศ.)'], y=df_series_filt['จำนวนเรื่อง_เฉลี่ย'],
            name='จำนวนซีรีส์ (เรื่อง)', marker_color=theme['bar_primary'],
            hovertemplate='ปี %{x}: %{y:.0f} เรื่อง<extra></extra>'
        ))
        fig1.add_trace(go.Scatter(
            x=df_series_filt['ปี (ค.ศ.)'], y=df_series_filt['จำนวนเรื่อง_เฉลี่ย'],
            name='เส้นแนวโน้ม (เรื่อง)', mode='lines+markers',
            line=dict(color=theme['line_trend'], width=2.5, shape='spline'),
            marker=dict(size=7, color=theme['line_trend']),
            hovertemplate='ปี %{x}: %{y:.0f} เรื่อง<extra></extra>'
        ))
        fig1 = apply_chart_theme(fig1, t=28)
        fig1.update_layout(xaxis=dict(tickmode='linear'), yaxis_title='จำนวนเรื่อง')
        st.plotly_chart(fig1, use_container_width=True)

with r1_c2:
    with st.container(border=True):
        st.markdown(f"""
            <div class="chart-header">
                <div>
                    <p class="chart-title">2. อันดับค่ายผู้ผลิตซีรีส์ Thai BL (Top {n_limit})</p>
                    <p class="chart-subtitle">จำนวนเรื่องสะสมแยกตามสีอัตลักษณ์โทนสบายตาของแต่ละค่าย</p>
                </div>
                <span class="badge">มิติที่ 2</span>
            </div>
        """, unsafe_allow_html=True)
        studio_colors = [get_studio_color(x) for x in df_studio_filt['ค่ายผู้ผลิต']]
        fig2 = go.Figure(go.Bar(
            x=df_studio_filt['จำนวนเรื่องสะสม'], y=df_studio_filt['ค่ายผู้ผลิต'],
            orientation='h', marker_color=studio_colors,
            hovertemplate='%{y}: %{x:.0f} เรื่อง<extra></extra>'
        ))
        fig2 = apply_chart_theme(fig2, t=10, r=15)
        fig2.update_layout(xaxis_title='จำนวนเรื่องสะสม')
        st.plotly_chart(fig2, use_container_width=True)

# ---------------------------------------------------------
# 9. กราฟแถวที่ 2: มิติที่ 3 และ มิติที่ 4
# ---------------------------------------------------------
r2_c1, r2_c2 = st.columns(2)

with r2_c1:
    with st.container(border=True):
        st.markdown(f"""
            <div class="chart-header">
                <div>
                    <p class="chart-title">3. จำนวนซีรีส์แยกตามช่องทาง/แพลตฟอร์ม</p>
                    <p class="chart-subtitle">เปรียบเทียบสัดส่วนการออกอากาศระหว่างสตรีมมิ่งและทีวีดิจิทัล</p>
                </div>
                <div>
                    <span class="badge">● ออนไลน์</span>
                    <span class="badge" style="background:rgba(43,76,126,0.2); color:{theme['ch_tv']} !important;">● ทีวีดิจิทัล</span>
                </div>
            </div>
        """, unsafe_allow_html=True)
        ch_colors = [theme['ch_online'] if 'ออนไลน์' in str(x) else theme['ch_tv'] for x in df_ch_filt['ประเภทช่องทาง']]
        fig3 = go.Figure(go.Bar(
            x=df_ch_filt['จำนวนเรื่อง_ตัวเลข'], y=df_ch_filt['ชื่อแพลตฟอร์ม / ช่อง'],
            orientation='h', marker_color=ch_colors,
            hovertemplate='%{y}: %{x:.0f} เรื่อง<extra></extra>'
        ))
        fig3 = apply_chart_theme(fig3, t=10, r=15)
        fig3.update_layout(xaxis_title='จำนวนเรื่องที่ฉาย')
        st.plotly_chart(fig3, use_container_width=True)

with r2_c2:
    with st.container(border=True):
        st.markdown("""
            <div class="chart-header">
                <div>
                    <p class="chart-title">4. แนวโน้มคะแนนรีวิวเฉลี่ยบน MyDramaList</p>
                    <p class="chart-subtitle">คะแนนความนิยมและคุณภาพบท/การผลิตเฉลี่ยรายปี (เต็ม 10 คะแนน)</p>
                </div>
                <span class="badge">มิติที่ 4</span>
            </div>
        """, unsafe_allow_html=True)
        df_pop_plot = df_pop_filt.dropna(subset=['MDL_Score_Avg'])
        fig4 = go.Figure(go.Scatter(
            x=df_pop_plot['ปี (ค.ศ.)'], y=df_pop_plot['MDL_Score_Avg'],
            mode='lines+markers', fill='tozeroy',
            fillcolor='rgba(142, 122, 181, 0.16)',
            line=dict(color='#9F8AC9', width=2.5, shape='spline'),
            marker=dict(size=7, color='#9F8AC9', line=dict(color=theme['plot_bg'], width=1.5)),
            hovertemplate='ปี %{x}: %{y:.2f} / 10<extra></extra>'
        ))
        fig4 = apply_chart_theme(fig4, t=10)
        fig4.update_layout(xaxis=dict(tickmode='linear'), yaxis=dict(range=[7.5, 9.2], title='คะแนน (เต็ม 10)'))
        st.plotly_chart(fig4, use_container_width=True)

# ---------------------------------------------------------
# 10. กราฟแถวที่ 3: มิติที่ 5 และ Forecasting
# ---------------------------------------------------------
r3_c1, r3_c2 = st.columns(2)

with r3_c1:
    with st.container(border=True):
        st.markdown("""
            <div class="chart-header">
                <div>
                    <p class="chart-title">5. แนวโน้มจำนวนผู้ชมเฉลี่ย (Watchers Avg)</p>
                    <p class="chart-subtitle">จำนวนบัญชีผู้ติดตามเฉลี่ยต่อเรื่องบนแพลตฟอร์มฐานข้อมูลสากล</p>
                </div>
                <span class="badge">มิติที่ 5</span>
            </div>
        """, unsafe_allow_html=True)
        df_view_plot = df_view_filt.dropna(subset=['Watchers_Avg'])
        fig5 = go.Figure(go.Scatter(
            x=df_view_plot['ปี (ค.ศ.)'], y=df_view_plot['Watchers_Avg'],
            mode='lines+markers', fill='tozeroy',
            fillcolor='rgba(200, 30, 30, 0.12)',
            line=dict(color=theme['accent'], width=2.5, shape='spline'),
            marker=dict(size=7, color=theme['accent'], line=dict(color=theme['plot_bg'], width=1.5)),
            hovertemplate='ปี %{x}: %{y:,.0f} บัญชี<extra></extra>'
        ))
        fig5 = apply_chart_theme(fig5, t=10)
        fig5.update_layout(xaxis=dict(tickmode='linear'), yaxis_title='จำนวนบัญชี (Watchers)')
        st.plotly_chart(fig5, use_container_width=True)

with r3_c2:
    with st.container(border=True):
        st.markdown(f"""
            <div class="chart-header">
                <div>
                    <p class="chart-title">6. แบบจำลองพยากรณ์แนวโน้มอนาคต (ปี 2027–2028)</p>
                    <p class="chart-subtitle">Linear Regression (R² = {r2_score:.4f}) คาดการณ์ {pred_2027} เรื่อง (2027) และ {pred_2028} เรื่อง (2028)</p>
                </div>
                <span class="badge">Forecasting</span>
            </div>
        """, unsafe_allow_html=True)
        x_future = np.array([x_all[-1], 2027, 2028])
        y_future = np.array([y_all[-1], pred_2027, pred_2028])
        x_trend = np.append(x_all, [2027, 2028])
        y_trend = slope * x_trend + intercept

        fig6 = go.Figure()
        fig6.add_trace(go.Scatter(
            x=x_all, y=y_all, mode='lines+markers', name='ข้อมูลจริง (2016–2026)',
            line=dict(color=theme['accent_gold'], width=2.5), marker=dict(size=8, color=theme['accent_gold'])
        ))
        fig6.add_trace(go.Scatter(
            x=x_future, y=y_future, mode='lines+markers', name='ค่าพยากรณ์ (2027–2028)',
            line=dict(color=theme['accent'], width=2.5, dash='dot'),
            marker=dict(size=10, color=theme['accent'], symbol='diamond')
        ))
        fig6.add_trace(go.Scatter(
            x=x_trend, y=y_trend, mode='lines', name='เส้นแนวโน้มเชิงเส้น (Trendline)',
            line=dict(color=theme['text_sub'], width=1.5, dash='dash')
        ))
        fig6 = apply_chart_theme(fig6, t=28)
        fig6.update_layout(xaxis=dict(tickmode='linear'), yaxis_title='จำนวนเรื่อง')
        st.plotly_chart(fig6, use_container_width=True)

# ---------------------------------------------------------
# 11. ตารางสำรวจข้อมูลเชิงลึก (Data Explorer)
# ---------------------------------------------------------
with st.container(border=True):
    st.markdown("""
        <div style="margin-bottom:10px;">
            <p class="chart-title" style="font-size:18px;">📁 ตารางสำรวจข้อมูลเชิงลึก (Data Explorer)</p>
            <p class="chart-subtitle">คลิกเลือกแท็บด้านล่างเพื่อตรวจสอบตัวเลขรายปี รายค่ายผู้ผลิต และช่องทางออกอากาศ</p>
        </div>
    """, unsafe_allow_html=True)

    tab_yr, tab_st, tab_ch = st.tabs(["สถิติรายปี & พยากรณ์", "อันดับค่ายผู้ผลิต", "ช่องทางออกอากาศ"])

    with tab_yr:
        df_merge = df_series[['ปี (ค.ศ.)', 'จำนวนเรื่อง_เฉลี่ย']].merge(
            df_pop[['ปี (ค.ศ.)', 'MDL_Score_Avg']], on='ปี (ค.ศ.)', how='left'
        ).merge(
            df_viewers[['ปี (ค.ศ.)', 'Watchers_Avg']], on='ปี (ค.ศ.)', how='left'
        )
        df_merge['สถานะข้อมูล'] = df_merge['ปี (ค.ศ.)'].apply(
            lambda y: "ข้อมูลจริง / กำลังฉาย" if y >= 2026 else "ข้อมูลจริง"
        )
        df_future_rows = pd.DataFrame([
            {'ปี (ค.ศ.)': 2027, 'จำนวนเรื่อง_เฉลี่ย': pred_2027, 'MDL_Score_Avg': np.nan, 'Watchers_Avg': np.nan, 'สถานะข้อมูล': 'ค่าพยากรณ์ (Linear Regression)'},
            {'ปี (ค.ศ.)': 2028, 'จำนวนเรื่อง_เฉลี่ย': pred_2028, 'MDL_Score_Avg': np.nan, 'Watchers_Avg': np.nan, 'สถานะข้อมูล': 'ค่าพยากรณ์ (Linear Regression)'}
        ])
        df_explorer = pd.concat([df_merge, df_future_rows], ignore_index=True)

        df_explorer_display = pd.DataFrame({
            'ปี (ค.ศ.)': df_explorer['ปี (ค.ศ.)'].astype(int),
            'จำนวนซีรีส์ (เรื่อง)': df_explorer.apply(
                lambda r: f"{int(r['จำนวนเรื่อง_เฉลี่ย'])} เรื่อง (คาดการณ์)" if r['ปี (ค.ศ.)'] >= 2027 else f"{int(r['จำนวนเรื่อง_เฉลี่ย'])} เรื่อง", axis=1
            ),
            'คะแนนรีวิวเฉลี่ย (MDL)': df_explorer['MDL_Score_Avg'].apply(lambda x: f"{x:.2f} / 10" if pd.notna(x) else "-"),
            'จำนวนผู้ชมเฉลี่ย (WATCHERS)': df_explorer.apply(
                lambda r: "-" if r['ปี (ค.ศ.)'] >= 2027 else (f"{int(r['Watchers_Avg']):,} บัญชี" if pd.notna(r['Watchers_Avg']) else "รอสรุปผลสิ้นปี"), axis=1
            ),
            'สถานะข้อมูล': df_explorer['สถานะข้อมูล']
        })
        st.dataframe(df_explorer_display, use_container_width=True, hide_index=True)

    with tab_st:
        st.dataframe(df_studio.sort_values('จำนวนเรื่องสะสม', ascending=False), use_container_width=True, hide_index=True)

    with tab_ch:
        st.dataframe(df_channel.sort_values('จำนวนเรื่อง_ตัวเลข', ascending=False), use_container_width=True, hide_index=True)
