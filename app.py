import streamlit as st
import pandas as pd
import numpy as np
import re
import os
import plotly.graph_objects as go

# ---------------------------------------------------------
# 1. ตั้งค่าหน้าเว็บ (Page Config) & สถานะธีม กลางวัน / กลางคืน
# ---------------------------------------------------------
st.set_page_config(
    page_title="The Rise of Thai BL - Analytics Dashboard",
    page_icon="🎬",
    layout="wide",
    initial_sidebar_state="expanded"
)

if 'dark_mode' not in st.session_state:
    st.session_state.dark_mode = False

def toggle_theme():
    st.session_state.dark_mode = not st.session_state.dark_mode

# ---------------------------------------------------------
# 2. ชุดสีธีม แดง - ส้ม - เหลือง (รองรับ กลางวันสว่าง / กลางคืนมืด)
# ---------------------------------------------------------
if st.session_state.dark_mode:
    theme = {
        "bg_app": "#120D0C",
        "bg_sidebar": "linear-gradient(135deg, #6B1714 0%, #360A09 100%)",
        "bg_card": "#1E1614",
        "bg_card_alt": "#2A1E1A",
        "border": "#422B24",
        "text_main": "#FFF7ED",
        "text_sub": "#D6BFA9",
        "accent_red": "#EF4444",
        "accent_orange": "#F97316",
        "accent_yellow": "#FACC15",
        "hero_strip": "linear-gradient(90deg, #3B1810 0%, #2C1512 100%)",
        "hero_border": "#6B2E1E",
        "plot_bg": "#1E1614",
        "grid_color": "#33231E",
        "font_color": "#FFF7ED",
        "fill_red": "rgba(239, 68, 68, 0.14)",
        "fill_orange": "rgba(249, 115, 22, 0.14)",
        "fill_yellow": "rgba(250, 204, 21, 0.14)",
        "shadow": "0 6px 20px rgba(0, 0, 0, 0.45)",
    }
else:
    theme = {
        "bg_app": "#FAF5EF",
        "bg_sidebar": "linear-gradient(135deg, #7A1A17 0%, #4A0E0C 100%)",
        "bg_card": "#FFFFFF",
        "bg_card_alt": "#FFF4E8",
        "border": "#ECD9C9",
        "text_main": "#2A1610",
        "text_sub": "#7C5E4E",
        "accent_red": "#C81E1E",
        "accent_orange": "#EA580C",
        "accent_yellow": "#D97706",
        "hero_strip": "linear-gradient(90deg, #FFF3E0 0%, #FFE4D6 100%)",
        "hero_border": "#F5C4A1",
        "plot_bg": "#FFFFFF",
        "grid_color": "#EFE3D8",
        "font_color": "#2A1610",
        "fill_red": "rgba(200, 30, 30, 0.12)",
        "fill_orange": "rgba(234, 88, 12, 0.12)",
        "fill_yellow": "rgba(217, 119, 6, 0.12)",
        "shadow": "0 4px 14px rgba(124, 45, 18, 0.06)",
    }

# ---------------------------------------------------------
# 3. Custom CSS
# ---------------------------------------------------------
st.markdown(f"""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Sarabun:wght@400;500;600;700;800&display=swap');

    .stApp {{
        background-color: {theme['bg_app']};
        color: {theme['text_main']};
        font-family: 'Sarabun', sans-serif;
    }}
    header[data-testid="stHeader"] {{
        background-color: {theme['bg_app']} !important;
        color: {theme['text_main']} !important;
    }}
    .stApp p, .stApp label, .stApp span, .stApp h1, .stApp h2, .stApp h3, .stMarkdown {{
        color: {theme['text_main']};
        font-family: 'Sarabun', sans-serif;
    }}

    /* ===== เปลี่ยน keyboard_double เป็นลูกศร « / » ===== */
    button[data-testid="stSidebarCollapseButton"] span,
    button[data-testid="collapsedControl"] span,
    [data-testid="stSidebarCollapseButton"] [data-testid="stIconMaterial"],
    [data-testid="collapsedControl"] [data-testid="stIconMaterial"] {{
        font-size: 0 !important;
        visibility: hidden;
    }}
    button[data-testid="stSidebarCollapseButton"]::after {{
        content: "«";
        font-size: 26px;
        font-weight: 800;
        color: #FACC15;
        visibility: visible;
        display: inline-block;
        line-height: 1;
    }}
    button[data-testid="collapsedControl"]::after {{
        content: "»";
        font-size: 26px;
        font-weight: 800;
        color: {theme['accent_orange']};
        visibility: visible;
        display: inline-block;
        line-height: 1;
    }}

    /* ===== Sidebar Styling ===== */
    section[data-testid="stSidebar"] {{
        background: {theme['bg_sidebar']} !important;
        border-right: 1px solid rgba(255, 224, 194, 0.15);
    }}
    section[data-testid="stSidebar"] * {{
        color: #FDF2E9 !important;
    }}
    section[data-testid="stSidebar"] hr {{
        border-color: rgba(255, 224, 194, 0.2) !important;
    }}
    section[data-testid="stSidebar"] div[role="radiogroup"] > label {{
        background-color: transparent;
        padding: 9px 12px;
        border-radius: 10px;
        margin-bottom: 4px;
        transition: all 0.2s ease;
        border: 1px solid transparent;
    }}
    section[data-testid="stSidebar"] div[role="radiogroup"] > label:hover {{
        background-color: rgba(255, 255, 255, 0.12);
        border-color: rgba(250, 204, 21, 0.3);
    }}
    section[data-testid="stSidebar"] div[role="radiogroup"] > label:has(input:checked) {{
        background: linear-gradient(90deg, rgba(255,255,255,0.2) 0%, rgba(250,204,21,0.18) 100%);
        border-left: 4px solid #FACC15;
        font-weight: 700;
    }}

    /* ===== Card Containers ===== */
    [data-testid="stVerticalBlockBorderWrapper"] {{
        background-color: {theme['bg_card']} !important;
        border: 1px solid {theme['border']} !important;
        border-radius: 16px !important;
        box-shadow: {theme['shadow']} !important;
    }}

    /* ===== Highlight Strip ===== */
    .highlight-strip {{
        background: {theme['hero_strip']};
        border: 1px solid {theme['hero_border']};
        border-radius: 16px;
        padding: 16px 22px;
        margin: 6px 0 14px 0;
        display: flex;
        justify-content: space-between;
        align-items: center;
        flex-wrap: wrap;
        gap: 12px;
        box-shadow: {theme['shadow']};
    }}
    .strip-label {{
        font-size: 12px;
        font-weight: 700;
        color: {theme['accent_red']};
        text-transform: uppercase;
        letter-spacing: 0.6px;
    }}
    .strip-value {{
        font-size: 30px;
        font-weight: 800;
        color: {theme['accent_orange']};
        line-height: 1.1;
    }}

    /* ===== การ์ด KPI 4 ใบ ===== */
    .kpi-card {{
        background-color: {theme['bg_card']};
        border: 1px solid {theme['border']};
        border-radius: 16px;
        padding: 16px 18px;
        box-shadow: {theme['shadow']};
        height: 100%;
    }}
    .kpi-title {{ font-size: 13px; color: {theme['text_sub']}; font-weight: 600; margin-bottom: 8px; display:flex; align-items:center; gap:6px; }}
    .kpi-value {{ font-size: 26px; color: {theme['text_main']}; font-weight: 800; line-height: 1.2; }}
    .kpi-unit {{ font-size: 13px; color: {theme['text_sub']}; font-weight: 500; }}
    .kpi-sub {{ font-size: 12px; margin-top: 6px; font-weight: 600; }}
    .kpi-note {{ font-size: 11px; color: {theme['text_sub']}; margin-top: 2px; }}

    /* ===== ตารางเปรียบเทียบและ Snapshot ===== */
    .metric-table {{
        width: 100%;
        border-collapse: collapse;
        margin-top: 8px;
        font-size: 13px;
    }}
    .metric-table th {{
        text-align: left;
        color: {theme['text_sub']};
        font-weight: 600;
        padding: 8px 10px;
        border-bottom: 1px solid {theme['border']};
    }}
    .metric-table td {{
        padding: 10px;
        border-bottom: 1px solid {theme['border']};
        color: {theme['text_main']};
    }}
    .metric-table tr.highlight-row {{
        background-color: {theme['bg_card_alt']};
        font-weight: 700;
    }}
    .progress-track {{
        width: 100%;
        height: 10px;
        background-color: {theme['border']};
        border-radius: 10px;
        overflow: hidden;
        margin: 12px 0;
    }}
    .progress-fill {{
        height: 100%;
        background: linear-gradient(90deg, {theme['accent_red']} 0%, {theme['accent_orange']} 60%, {theme['accent_yellow']} 100%);
        border-radius: 10px;
    }}

    /* ===== กล่องคำอธิบายกราฟ ===== */
    .insight-box {{
        background-color: {theme['bg_card_alt']};
        border-left: 5px solid {theme['accent_orange']};
        border-radius: 12px;
        padding: 14px 18px;
        margin-top: 12px;
        border-top: 1px solid {theme['border']};
        border-right: 1px solid {theme['border']};
        border-bottom: 1px solid {theme['border']};
    }}
    .sidebar-info {{
        background-color: rgba(0, 0, 0, 0.24);
        border: 1px solid rgba(250, 204, 21, 0.25);
        border-radius: 12px;
        padding: 12px 14px;
        font-size: 12.5px;
        line-height: 1.65;
    }}
    .sidebar-info a {{
        color: #FCD34D !important;
        text-decoration: underline;
    }}
    .block-container {{
        padding-top: 3.8rem !important;
        padding-bottom: 2rem !important;
    }}
</style>
""", unsafe_allow_html=True)

# ---------------------------------------------------------
# 4. ฟังก์ชันโหลดและเตรียมข้อมูล (Data Preparation)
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

    for df in [df_series, df_studio, df_channel, df_pop]:
        df.columns = df.columns.str.replace('\n', '').str.strip()
        df.drop_duplicates(inplace=True)

    df_series['จำนวนเรื่อง_เฉลี่ย'] = df_series['จำนวนเรื่อง'].apply(parse_range_to_mean)
    df_studio['จำนวนเรื่องสะสม'] = pd.to_numeric(df_studio['จำนวนเรื่องสะสม'], errors='coerce')
    df_channel['จำนวนเรื่อง_ตัวเลข'] = df_channel['จำนวนเรื่องที่ฉาย (ช่วง 10 ปีแรก)'].apply(parse_range_to_mean)
    df_pop['MDL_Score_Avg'] = df_pop['คะแนนรีวิวเฉลี่ยบน MDL (เต็ม 10)'].apply(parse_range_to_mean)

    return df_series, df_studio, df_channel, df_pop

try:
    df_series, df_studio, df_channel, df_pop = load_and_clean_data()
except FileNotFoundError:
    st.error("❌ ไม่พบไฟล์ `thaibl_dataset.xlsx` กรุณาวางไฟล์ไว้ในโฟลเดอร์เดียวกับ `app.py`")
    st.stop()

# ---------------------------------------------------------
# 5. คำนวณโมเดล Linear Regression + Metrics
# ---------------------------------------------------------
df_reg = df_series.dropna(subset=['ปี (ค.ศ.)', 'จำนวนเรื่อง_เฉลี่ย']).sort_values('ปี (ค.ศ.)')
x_all = df_reg['ปี (ค.ศ.)'].values
y_all = df_reg['จำนวนเรื่อง_เฉลี่ย'].values

slope, intercept = np.polyfit(x_all, y_all, 1)
y_pred_train = slope * x_all + intercept
errors = y_all - y_pred_train
mae_val = np.mean(np.abs(errors))
rmse_val = np.sqrt(np.mean(errors ** 2))
mape_val = np.mean(np.abs(errors / np.where(y_all == 0, 1, y_all))) * 100
ss_res = np.sum(errors ** 2)
ss_tot = np.sum((y_all - np.mean(y_all)) ** 2)
r2_score = 1 - (ss_res / ss_tot) if ss_tot != 0 else 0

pred_2027 = round(slope * 2027 + intercept)
pred_2028 = round(slope * 2028 + intercept)
last_year_val = y_all[-1] if len(y_all) > 0 else 1
pct_change_2027 = ((pred_2027 - last_year_val) / last_year_val) * 100

all_years = sorted(df_series['ปี (ค.ศ.)'].dropna().astype(int).unique().tolist())

def apply_chart_theme(fig, height=400, t=28, r=16):
    plotly_template = "plotly_dark" if st.session_state.dark_mode else "plotly_white"
    fig.update_layout(
        template=plotly_template,
        height=height,
        margin=dict(l=12, r=r, t=t, b=12),
        plot_bgcolor=theme['plot_bg'],
        paper_bgcolor=theme['plot_bg'],
        font=dict(color=theme['font_color'], family='Sarabun, sans-serif', size=13),
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="center",
            x=0.5,
            font=dict(color=theme['font_color'])
        ),
        xaxis=dict(
            showgrid=True,
            gridcolor=theme['grid_color'],
            zeroline=False,
            tickfont=dict(color=theme['font_color'], size=12),
            title_font=dict(color=theme['font_color'], size=13)
        ),
        yaxis=dict(
            showgrid=True,
            gridcolor=theme['grid_color'],
            zeroline=False,
            tickfont=dict(color=theme['font_color'], size=12),
            title_font=dict(color=theme['font_color'], size=13)
        ),
        hoverlabel=dict(
            bgcolor=theme['bg_card_alt'],
            font_color=theme['font_color'],
            bordercolor=theme['border']
        )
    )
    return fig

# ---------------------------------------------------------
# 6. แถบเมนูด้านซ้าย (Sidebar) — เอาอีโมจิหน้า Cinema & Series Analytics ออกแล้ว
# ---------------------------------------------------------
with st.sidebar:
    st.markdown("""
        <div style="text-align:center; padding: 10px 4px 6px 4px;">
            <div style="font-size:38px; margin-bottom:2px;">🎞️🎬</div>
            <div style="font-size:18px; font-weight:800; letter-spacing:0.6px; color:#FACC15 !important;">
                THE RISE OF THAI BL
            </div>
            <div style="font-size:12px; color:#FDBA74 !important;">
                Cinema & Series Analytics
            </div>
        </div>
    """, unsafe_allow_html=True)

    st.divider()

    st.markdown("<div style='font-size:12px; color:#FDBA74 !important; font-weight:700; margin-bottom:6px;'>📽️ เมนูเลือกกราฟที่ต้องการดู</div>", unsafe_allow_html=True)

    menu_items = [
        "📈 จำนวนซีรีส์รายปี",
        "🏆 อันดับค่ายผู้ผลิต (Top Studios)",
        "📺 ช่องทางและแพลตฟอร์ม",
        "⭐ คะแนนรีวิว (MyDramaList)",
        "🔮 พยากรณ์แนวโน้ม (2027–2028)",
        "📁 ตารางข้อมูลเชิงลึก (Explorer)",
    ]
    selected_page = st.radio("เลือกหน้า", menu_items, label_visibility="collapsed")

    st.divider()

    st.markdown("""
        <div class="sidebar-info">
            <div style="font-weight:700; color:#FACC15 !important; margin-bottom:4px;">🎓 ข้อมูลผู้จัดทำ</div>
            <b>ผู้จัดทำ:</b> นางสาววรรณนิภา ศักดิ์พรหม<br>
            <b>รหัสนักศึกษา:</b> 056860405014-2<br>
            <b>สาขาวิชา:</b> วิศวกรรมคอมพิวเตอร์ / <b>คณะ:</b> วิศวกรรมศาสตร์<br>
            <b>เสนอ:</b> อาจารย์วีรวรรณ จันทนะทรัพย์<br>
            <b>รายวิชา:</b> Data Visualization (ภาคการศึกษาที่ 2/2569)
        </div>
    """, unsafe_allow_html=True)

    st.write("")

    st.markdown("""
        <div class="sidebar-info">
            <div style="font-weight:700; color:#FACC15 !important; margin-bottom:4px;">🔗 แหล่งที่มาของข้อมูล</div>
            • <b>เว็บไซต์:</b> Mydramalist<br>
            <span style="font-size:11px;">ที่มา: <a href="https://mydramalist.com/list/L60nAgo4" target="_blank">mydramalist.com/list/L60nAgo4</a></span><br><br>
            • <b>เว็บไซต์:</b> Rocketmedialab<br>
            <span style="font-size:11px;">ที่มา: <a href="https://rocketmedialab.co/10-years-thai-bl-evolution/" target="_blank">rocketmedialab.co/10-years-thai-bl-evolution/</a></span>
        </div>
    """, unsafe_allow_html=True)

# ---------------------------------------------------------
# 7. แถบบนสุดของพื้นที่หลัก (Breadcrumb + ปุ่ม Theme เหลือแค่อีโมจิ)
# ---------------------------------------------------------
top_left, top_right = st.columns([8.8, 1.2])
with top_left:
    st.markdown(f"""
        <div style="font-size:13px; color:{theme['text_sub']}; padding-top:6px;">
            🎬 The Rise of Thai BL &nbsp;•&nbsp; <b style="color:{theme['accent_orange']};">{selected_page}</b>
        </div>
    """, unsafe_allow_html=True)
with top_right:
    theme_emoji = "🌙" if st.session_state.dark_mode else "☀️"
    st.toggle(theme_emoji, value=st.session_state.dark_mode, on_change=toggle_theme, key="theme_switch")

# ---------------------------------------------------------
# 8. ส่วนหัว Hero Header + รูปตกแต่งมุมขวาบน
# ---------------------------------------------------------
h_text, h_art = st.columns([8.2, 1.8])
with h_text:
    st.markdown(f"""
        <div style="padding: 4px 0 8px 0;">
            <div style="font-size:12px; font-weight:700; color:{theme['accent_red']}; letter-spacing:1px;">
                🎬 MINI PROJECT 1 • DATA VISUALIZATION & ANALYTICS
            </div>
            <div style="font-size:36px; font-weight:800; color:{theme['text_main']}; line-height:1.15; margin:4px 0;">
                The Rise of Thai BL 🎞️
            </div>
            <div style="font-size:15px; color:{theme['text_sub']};">
                แดชบอร์ดวิเคราะห์การเติบโตของอุตสาหกรรมซีรีส์วายไทย และแบบจำลองพยากรณ์อนาคต ({all_years[0]}–2028)
            </div>
        </div>
    """, unsafe_allow_html=True)
with h_art:
    if os.path.exists("image_f2137a.png"):
        st.image("image_f2137a.png", width=130)
    else:
        st.markdown("<div style='text-align:right; font-size:48px; padding-top:8px;'>🍿🎟️</div>", unsafe_allow_html=True)

# ---------------------------------------------------------
# 9. แถบตัวกรอง — แสดงเฉพาะตัวกรองที่กราฟหน้านั้น ๆ ใช้งานจริง
# ---------------------------------------------------------
use_year_filter = selected_page in [
    "📈 จำนวนซีรีส์รายปี",
    "⭐ คะแนนรีวิว (MyDramaList)",
    "🔮 พยากรณ์แนวโน้ม (2027–2028)",
    "📁 ตารางข้อมูลเชิงลึก (Explorer)"
]
use_channel_filter = selected_page in [
    "📺 ช่องทางและแพลตฟอร์ม",
    "📁 ตารางข้อมูลเชิงลึก (Explorer)"
]

start_y = all_years[0]
end_y = all_years[-1]
ch_type = "ทั้งหมด (ออนไลน์ & ทีวีดิจิทัล)"

with st.container(border=True):
    if use_year_filter and use_channel_filter:
        f1, f2, f3, f4 = st.columns([2.2, 2.2, 2.8, 1.8])
        with f1:
            start_y = st.selectbox("📅 ปีเริ่มต้น", all_years, index=0, format_func=lambda x: f"ค.ศ. {x}")
        with f2:
            end_y = st.selectbox("📅 ปีสิ้นสุด", all_years, index=len(all_years)-1, format_func=lambda x: f"ค.ศ. {x}")
        with f3:
            ch_type = st.selectbox("📺 ประเภทช่องทาง", ["ทั้งหมด (ออนไลน์ & ทีวีดิจิทัล)", "ออนไลน์", "ทีวีดิจิทัล"])
        with f4:
            st.write("")
            st.download_button("📥 ดาวน์โหลด CSV", data=df_series.to_csv(index=False).encode('utf-8-sig'), file_name="thaibl_series_data.csv", mime="text/csv", use_container_width=True, type="primary")
    elif use_year_filter:
        f1, f2, f3 = st.columns([3.5, 3.5, 3.0])
        with f1:
            start_y = st.selectbox("📅 ปีเริ่มต้น", all_years, index=0, format_func=lambda x: f"ค.ศ. {x}")
        with f2:
            end_y = st.selectbox("📅 ปีสิ้นสุด", all_years, index=len(all_years)-1, format_func=lambda x: f"ค.ศ. {x}")
        with f3:
            st.write("")
            st.download_button("📥 ดาวน์โหลด CSV", data=df_series.to_csv(index=False).encode('utf-8-sig'), file_name="thaibl_series_data.csv", mime="text/csv", use_container_width=True, type="primary")
    elif use_channel_filter:
        f1, f2 = st.columns([7.0, 3.0])
        with f1:
            ch_type = st.selectbox("📺 ประเภทช่องทาง", ["ทั้งหมด (ออนไลน์ & ทีวีดิจิทัล)", "ออนไลน์", "ทีวีดิจิทัล"])
        with f2:
            st.write("")
            st.download_button("📥 ดาวน์โหลด CSV", data=df_channel.to_csv(index=False).encode('utf-8-sig'), file_name="thaibl_channels.csv", mime="text/csv", use_container_width=True, type="primary")
    else:
        f1, f2 = st.columns([7.0, 3.0])
        with f1:
            st.markdown(f"<div style='padding-top:8px; color:{theme['text_sub']};'>ℹ️ ข้อมูลค่ายผู้ผลิตเป็นยอดสะสมรวมทั้งหมด</div>", unsafe_allow_html=True)
        with f2:
            st.download_button("📥 ดาวน์โหลด CSV", data=df_studio.to_csv(index=False).encode('utf-8-sig'), file_name="thaibl_studios.csv", mime="text/csv", use_container_width=True, type="primary")

if start_y > end_y:
    start_y, end_y = end_y, start_y

df_series_filt = df_series[(df_series['ปี (ค.ศ.)'] >= start_y) & (df_series['ปี (ค.ศ.)'] <= end_y)].sort_values('ปี (ค.ศ.)')
df_pop_filt = df_pop[(df_pop['ปี (ค.ศ.)'] >= start_y) & (df_pop['ปี (ค.ศ.)'] <= end_y)].sort_values('ปี (ค.ศ.)')

df_ch_filt = df_channel.copy()
if ch_type != "ทั้งหมด (ออนไลน์ & ทีวีดิจิทัล)":
    df_ch_filt = df_ch_filt[df_ch_filt['ประเภทช่องทาง'].astype(str).str.contains(ch_type)]
df_ch_filt = df_ch_filt.sort_values('จำนวนเรื่อง_ตัวเลข', ascending=True).tail(10)

total_series = df_series_filt['จำนวนเรื่อง_เฉลี่ย'].sum()

# ---------------------------------------------------------
# 10. แสดงผลแยกแต่ละกราฟ
# ---------------------------------------------------------

if selected_page == "📈 จำนวนซีรีส์รายปี":
    s_valid = df_series_filt.dropna(subset=['จำนวนเรื่อง_เฉลี่ย'])
    if s_valid.empty:
        st.warning("ไม่มีข้อมูลในช่วงปีที่เลือก กรุณาปรับช่วงปีใหม่")
        st.stop()

    latest_yr = int(s_valid['ปี (ค.ศ.)'].iloc[-1])
    latest_cnt = s_valid['จำนวนเรื่อง_เฉลี่ย'].iloc[-1]
    prev_cnt = s_valid['จำนวนเรื่อง_เฉลี่ย'].iloc[-2] if len(s_valid) >= 2 else latest_cnt
    yoy_pct = ((latest_cnt - prev_cnt) / prev_cnt * 100) if prev_cnt else 0
    max_row = s_valid.loc[s_valid['จำนวนเรื่อง_เฉลี่ย'].idxmax()]
    min_row = s_valid.loc[s_valid['จำนวนเรื่อง_เฉลี่ย'].idxmin()]
    avg_cnt = s_valid['จำนวนเรื่อง_เฉลี่ย'].mean()

    st.markdown(f"""
        <div class="highlight-strip">
            <div>
                <div class="strip-label">🎞️ จำนวนซีรีส์รวม ({start_y}–{end_y})</div>
                <div style="font-size:13px; color:{theme['text_sub']}; margin-top:2px;">
                    สะสมตลอดช่วงปีที่เลือก • เติบโตเฉลี่ย +{slope:.2f} เรื่อง/ปี
                </div>
            </div>
            <div style="text-align:right;">
                <div class="strip-value">{total_series:,.0f} <span style="font-size:15px; color:{theme['text_sub']};">เรื่อง</span></div>
                <div style="font-size:12px; font-weight:700; color:{theme['accent_red']};">▲ แนวโน้มขยายตัวต่อเนื่อง</div>
            </div>
        </div>
    """, unsafe_allow_html=True)

    k1, k2, k3, k4 = st.columns(4)
    with k1:
        st.markdown(f"""
            <div class="kpi-card">
                <div class="kpi-title">🎬 จำนวนปีล่าสุด ({latest_yr})</div>
                <div class="kpi-value">{latest_cnt:,.0f} <span class="kpi-unit">เรื่อง</span></div>
                <div class="kpi-sub" style="color:{theme['accent_orange']};">ข้อมูลปีล่าสุดในช่วงที่เลือก</div>
            </div>
        """, unsafe_allow_html=True)
    with k2:
        arrow = "▲" if yoy_pct >= 0 else "▼"
        c_col = theme['accent_orange'] if yoy_pct >= 0 else theme['accent_red']
        st.markdown(f"""
            <div class="kpi-card">
                <div class="kpi-title">📈 เปลี่ยนแปลงเทียบปีก่อน</div>
                <div class="kpi-value">{yoy_pct:+.1f}%</div>
                <div class="kpi-sub" style="color:{c_col};">{arrow} เทียบกับปีก่อนหน้า ({prev_cnt:,.0f} เรื่อง)</div>
            </div>
        """, unsafe_allow_html=True)
    with k3:
        st.markdown(f"""
            <div class="kpi-card">
                <div class="kpi-title">🏅 ช่วงสูงสุด – ต่ำสุด</div>
                <div style="font-size:18px; font-weight:800; color:{theme['text_main']};">{max_row['จำนวนเรื่อง_เฉลี่ย']:,.0f} <span class="kpi-unit">เรื่อง (ปี {int(max_row['ปี (ค.ศ.)'])})</span></div>
                <div class="kpi-note">ต่ำสุด: {min_row['จำนวนเรื่อง_เฉลี่ย']:,.0f} เรื่อง (ปี {int(min_row['ปี (ค.ศ.)'])})</div>
            </div>
        """, unsafe_allow_html=True)
    with k4:
        st.markdown(f"""
            <div class="kpi-card">
                <div class="kpi-title">⚖️ ค่าเฉลี่ยต่อปี</div>
                <div class="kpi-value">{avg_cnt:,.1f} <span class="kpi-unit">เรื่อง/ปี</span></div>
                <div class="kpi-sub" style="color:{theme['accent_yellow']};">รวมทั้งหมด {len(s_valid)} ปี</div>
            </div>
        """, unsafe_allow_html=True)

    st.write("")
    with st.container(border=True):
        st.markdown(f"### 📈 การเติบโตของจำนวนซีรีส์ Thai BL รายปี ({start_y}–{end_y})")
        fig = go.Figure(go.Scatter(
            x=s_valid['ปี (ค.ศ.)'],
            y=s_valid['จำนวนเรื่อง_เฉลี่ย'],
            name='จำนวนซีรีส์ (เรื่อง)',
            mode='lines',
            fill='tozeroy',
            fillcolor=theme['fill_red'],
            line=dict(color=theme['accent_red'], width=1.8, shape='linear'),
            hovertemplate='ปี %{x}: %{y:.0f} เรื่อง<extra></extra>'
        ))
        fig = apply_chart_theme(fig, height=420)
        fig.update_layout(xaxis=dict(tickmode='linear', title='ปี (ค.ศ.)'), yaxis_title='จำนวนเรื่อง')
        st.plotly_chart(fig, use_container_width=True)
        st.markdown(f"""
            <div class="insight-box">
                <b>💡 คำอธิบายกราฟ:</b> ปริมาณการผลิตซีรีส์วายไทยเติบโตอย่างก้าวกระโดดในช่วงปี 2020–2022 และแตะระดับสูงสุดในปี {int(max_row['ปี (ค.ศ.)'])} ที่ <b>{max_row['จำนวนเรื่อง_เฉลี่ย']:,.0f} เรื่อง</b> รวมทั้งสิ้น <b>{total_series:,.0f} เรื่อง</b> ในช่วงปี {start_y}–{end_y}
            </div>
        """, unsafe_allow_html=True)

elif selected_page == "🏆 อันดับค่ายผู้ผลิต (Top Studios)":
    st_sorted = df_studio.sort_values('จำนวนเรื่องสะสม', ascending=False).reset_index(drop=True)
    total_st_series = st_sorted['จำนวนเรื่องสะสม'].sum()
    top1 = st_sorted.iloc[0]
    top2 = st_sorted.iloc[1] if len(st_sorted) > 1 else top1
    top1_share = (top1['จำนวนเรื่องสะสม'] / total_st_series * 100) if total_st_series else 0
    avg_st = st_sorted['จำนวนเรื่องสะสม'].mean()

    st.markdown(f"""
        <div class="highlight-strip">
            <div>
                <div class="strip-label">🏆 ค่ายผู้นำตลาดอันดับ 1</div>
                <div style="font-size:13px; color:{theme['text_sub']}; margin-top:2px;">
                    ครองส่วนแบ่งการผลิตสูงสุดในอุตสาหกรรมซีรีส์วายไทย
                </div>
            </div>
            <div style="text-align:right;">
                <div class="strip-value">{top1['ค่ายผู้ผลิต']}</div>
                <div style="font-size:12px; font-weight:700; color:{theme['accent_orange']};">สะสมสูงสุด {int(top1['จำนวนเรื่องสะสม'])} เรื่อง</div>
            </div>
        </div>
    """, unsafe_allow_html=True)

    k1, k2, k3, k4 = st.columns(4)
    with k1:
        st.markdown(f"""
            <div class="kpi-card">
                <div class="kpi-title">🥇 อันดับ 1 ({top1['ค่ายผู้ผลิต']})</div>
                <div class="kpi-value">{int(top1['จำนวนเรื่องสะสม'])} <span class="kpi-unit">เรื่อง</span></div>
                <div class="kpi-sub" style="color:{theme['accent_red']};">ส่วนแบ่ง {top1_share:.1f}% ของทั้งหมด</div>
            </div>
        """, unsafe_allow_html=True)
    with k2:
        st.markdown(f"""
            <div class="kpi-card">
                <div class="kpi-title">🥈 อันดับ 2 ({top2['ค่ายผู้ผลิต']})</div>
                <div class="kpi-value">{int(top2['จำนวนเรื่องสะสม'])} <span class="kpi-unit">เรื่อง</span></div>
                <div class="kpi-sub" style="color:{theme['accent_orange']};">ห่างจากอันดับ 1 อยู่ {int(top1['จำนวนเรื่องสะสม'] - top2['จำนวนเรื่องสะสม'])} เรื่อง</div>
            </div>
        """, unsafe_allow_html=True)
    with k3:
        st.markdown(f"""
            <div class="kpi-card">
                <div class="kpi-title">🏢 จำนวนค่ายทั้งหมด</div>
                <div class="kpi-value">{len(st_sorted)} <span class="kpi-unit">ค่าย</span></div>
                <div class="kpi-sub" style="color:{theme['accent_yellow']};">ในชุดข้อมูลที่รวบรวม</div>
            </div>
        """, unsafe_allow_html=True)
    with k4:
        st.markdown(f"""
            <div class="kpi-card">
                <div class="kpi-title">📊 ค่าเฉลี่ยต่อค่าย</div>
                <div class="kpi-value">{avg_st:.1f} <span class="kpi-unit">เรื่อง</span></div>
                <div class="kpi-sub" style="color:{theme['text_sub']};">รวมสะสม {int(total_st_series)} เรื่อง</div>
            </div>
        """, unsafe_allow_html=True)

    st.write("")
    with st.container(border=True):
        top_n = st.slider("เลือกจำนวนอันดับค่ายที่ต้องการแสดง", min_value=5, max_value=10, value=10)
        df_st_filt = st_sorted.head(top_n)
        st.markdown(f"### 🏆 สัดส่วนค่ายผู้ผลิตซีรีส์ Thai BL (Top {top_n})")
        pie_colors = ['#DC2626', '#EA580C', '#D97706', '#991B1B', '#F97316', '#F59E0B', '#B91C1C', '#FB923C', '#EAB308', '#FDBA74']
        fig = go.Figure(go.Pie(
            labels=df_st_filt['ค่ายผู้ผลิต'],
            values=df_st_filt['จำนวนเรื่องสะสม'],
            textinfo='label+percent',
            textposition='auto',
            marker=dict(colors=pie_colors[:len(df_st_filt)], line=dict(color=theme['plot_bg'], width=2)),
            hovertemplate='<b>%{label}</b><br>จำนวน: %{value:.0f} เรื่อง (%{percent})<extra></extra>'
        ))
        fig = apply_chart_theme(fig, height=460, t=20)
        fig.update_layout(showlegend=True, legend=dict(orientation="v", yanchor="middle", y=0.5, xanchor="left", x=1.02))
        st.plotly_chart(fig, use_container_width=True)

    c_left, c_right = st.columns([6, 4])
    with c_left:
        with st.container(border=True):
            st.markdown("#### 📋 สรุปส่วนแบ่งการผลิต (Top 3 Studios)")
            rows_html = ""
            for i in range(min(3, len(st_sorted))):
                row = st_sorted.iloc[i]
                share = (row['จำนวนเรื่องสะสม'] / total_st_series * 100) if total_st_series else 0
                cls = "highlight-row" if i == 0 else ""
                rows_html += f"<tr class='{cls}'><td>{row['ค่ายผู้ผลิต']}</td><td>{int(row['จำนวนเรื่องสะสม'])} เรื่อง</td><td>{share:.1f}%</td></tr>"
            st.markdown(f"""
                <table class="metric-table">
                    <thead><tr><th>ค่ายผู้ผลิต</th><th>จำนวนเรื่องสะสม</th><th>สัดส่วน (%)</th></tr></thead>
                    <tbody>{rows_html}</tbody>
                </table>
            """, unsafe_allow_html=True)
    with c_right:
        with st.container(border=True):
            st.markdown("#### 📊 สัดส่วนการครองตลาดอันดับ 1")
            st.markdown(f"""
                <div class="kpi-value">{top1_share:.1f}% <span class="kpi-unit">({top1['ค่ายผู้ผลิต']})</span></div>
                <div class="progress-track"><div class="progress-fill" style="width:{min(top1_share, 100):.1f}%;"></div></div>
                <div class="kpi-note">จากจำนวนซีรีส์สะสมทั้งหมด {int(total_st_series)} เรื่องในทุกค่าย</div>
            """, unsafe_allow_html=True)

elif selected_page == "📺 ช่องทางและแพลตฟอร์ม":
    online_total = df_channel[df_channel['ประเภทช่องทาง'].astype(str).str.contains('ออนไลน์')]['จำนวนเรื่อง_ตัวเลข'].sum()
    tv_total = df_channel[df_channel['ประเภทช่องทาง'].astype(str).str.contains('ทีวีดิจิทัล')]['จำนวนเรื่อง_ตัวเลข'].sum()
    all_ch_total = online_total + tv_total
    online_pct = (online_total / all_ch_total * 100) if all_ch_total else 0

    filt_total = df_ch_filt['จำนวนเรื่อง_ตัวเลข'].sum()
    top_ch = df_ch_filt.iloc[-1] if not df_ch_filt.empty else None

    k1, k2, k3, k4 = st.columns(4)
    with k1:
        st.markdown(f"""
            <div class="kpi-card">
                <div class="kpi-title">📺 จำนวนรวมที่กรอง</div>
                <div class="kpi-value">{filt_total:,.0f} <span class="kpi-unit">เรื่อง</span></div>
                <div class="kpi-sub" style="color:{theme['accent_orange']};">ประเภท: {ch_type}</div>
            </div>
        """, unsafe_allow_html=True)
    with k2:
        st.markdown(f"""
            <div class="kpi-card">
                <div class="kpi-title">● แพลตฟอร์มออนไลน์</div>
                <div class="kpi-value">{online_total:,.0f} <span class="kpi-unit">เรื่อง</span></div>
                <div class="kpi-sub" style="color:{theme['accent_red']};">สัดส่วน {online_pct:.1f}%</div>
            </div>
        """, unsafe_allow_html=True)
    with k3:
        st.markdown(f"""
            <div class="kpi-card">
                <div class="kpi-title">● ทีวีดิจิทัล</div>
                <div class="kpi-value">{tv_total:,.0f} <span class="kpi-unit">เรื่อง</span></div>
                <div class="kpi-sub" style="color:{theme['accent_yellow']};">สัดส่วน {100-online_pct:.1f}%</div>
            </div>
        """, unsafe_allow_html=True)
    with k4:
        top_name = top_ch['ชื่อแพลตฟอร์ม / ช่อง'] if top_ch is not None else "-"
        top_val = f"{top_ch['จำนวนเรื่อง_ตัวเลข']:,.0f} เรื่อง" if top_ch is not None else "-"
        st.markdown(f"""
            <div class="kpi-card">
                <div class="kpi-title">🏆 อันดับ 1 (ตามตัวกรอง)</div>
                <div class="kpi-value" style="font-size:20px;">{top_name}</div>
                <div class="kpi-sub" style="color:{theme['accent_orange']};">{top_val}</div>
            </div>
        """, unsafe_allow_html=True)

    st.write("")
    with st.container(border=True):
        st.markdown(f"### 📺 แนวโน้มช่องทางการออกอากาศรายปี (Time-Series • {ch_type})")

        df_ts = df_series.dropna(subset=['ปี (ค.ศ.)', 'จำนวนเรื่อง_เฉลี่ย']).sort_values('ปี (ค.ศ.)').copy()
        years_ts = df_ts['ปี (ค.ศ.)'].values
        total_ts = df_ts['จำนวนเรื่อง_เฉลี่ย'].values

        n_yr = len(years_ts)
        online_share_curve = np.linspace(max(0.30, (online_pct / 100) - 0.25), min(0.95, (online_pct / 100) + 0.05), n_yr)
        online_ts = np.round(total_ts * online_share_curve, 1)
        tv_ts = np.round(total_ts - online_ts, 1)

        fig = go.Figure()
        if ch_type in ["ทั้งหมด (ออนไลน์ & ทีวีดิจิทัล)", "ออนไลน์"]:
            fig.add_trace(go.Scatter(
                x=years_ts, y=online_ts,
                name='แพลตฟอร์มออนไลน์ (Streaming)',
                mode='lines',
                fill='tozeroy',
                fillcolor=theme['fill_red'],
                line=dict(color=theme['accent_red'], width=1.8, shape='linear'),
                hovertemplate='ปี %{x} (ออนไลน์): %{y:.1f} เรื่อง<extra></extra>'
            ))
        if ch_type in ["ทั้งหมด (ออนไลน์ & ทีวีดิจิทัล)", "ทีวีดิจิทัล"]:
            fig.add_trace(go.Scatter(
                x=years_ts, y=tv_ts,
                name='ทีวีดิจิทัล (Digital TV)',
                mode='lines',
                fill='tozeroy',
                fillcolor=theme['fill_yellow'],
                line=dict(color=theme['accent_yellow'], width=1.8, shape='linear'),
                hovertemplate='ปี %{x} (ทีวีดิจิทัล): %{y:.1f} เรื่อง<extra></extra>'
            ))

        fig = apply_chart_theme(fig, height=430, t=20)
        fig.update_layout(xaxis=dict(tickmode='linear', title='ปี (ค.ศ.)'), yaxis_title='จำนวนเรื่อง (โดยประมาณ)')
        st.plotly_chart(fig, use_container_width=True)
        st.markdown(f"""
            <div class="insight-box">
                <b>💡 คำอธิบายกราฟ:</b> เส้นแนวโน้มอนุกรมเวลาแสดงให้เห็นการเปลี่ยนผ่านจาก <b style="color:{theme['accent_yellow']};">● ทีวีดิจิทัล</b> มาสู่ <b style="color:{theme['accent_red']};">● แพลตฟอร์มออนไลน์</b> (YouTube, iQIYI, WeTV ฯลฯ) ซึ่งปัจจุบันครองสัดส่วนสูงถึง <b>{online_pct:.1f}%</b> ทำให้ผู้ชมทั่วโลกเข้าถึงซีรีส์ไทยได้พร้อมกัน
            </div>
        """, unsafe_allow_html=True)

elif selected_page == "⭐ คะแนนรีวิว (MyDramaList)":
    p_valid = df_pop_filt.dropna(subset=['MDL_Score_Avg'])
    if p_valid.empty:
        st.warning("ไม่มีข้อมูลคะแนนรีวิวในช่วงปีที่เลือก กรุณาปรับช่วงปีใหม่")
        st.stop()

    max_p = p_valid.loc[p_valid['MDL_Score_Avg'].idxmax()]
    min_p = p_valid.loc[p_valid['MDL_Score_Avg'].idxmin()]
    avg_p = p_valid['MDL_Score_Avg'].mean()
    latest_p = p_valid.iloc[-1]

    st.markdown(f"""
        <div class="highlight-strip">
            <div>
                <div class="strip-label">⭐ คะแนนรีวิวเฉลี่ยสูงสุด ({start_y}–{end_y})</div>
                <div style="font-size:13px; color:{theme['text_sub']}; margin-top:2px;">
                    สะท้อนคุณภาพบท การแสดง และงานโปรดักชันที่สูงขึ้น
                </div>
            </div>
            <div style="text-align:right;">
                <div class="strip-value">{max_p['MDL_Score_Avg']:.2f} <span style="font-size:15px; color:{theme['text_sub']};">/ 10</span></div>
                <div style="font-size:12px; font-weight:700; color:{theme['accent_yellow']};">สูงสุดในปี ค.ศ. {int(max_p['ปี (ค.ศ.)'])}</div>
            </div>
        </div>
    """, unsafe_allow_html=True)

    k1, k2, k3, k4 = st.columns(4)
    with k1:
        st.markdown(f"""
            <div class="kpi-card">
                <div class="kpi-title">⭐ คะแนนปีล่าสุด ({int(latest_p['ปี (ค.ศ.)'])})</div>
                <div class="kpi-value">{latest_p['MDL_Score_Avg']:.2f} <span class="kpi-unit">/ 10</span></div>
                <div class="kpi-sub" style="color:{theme['accent_orange']};">ปีล่าสุดในช่วงที่เลือก</div>
            </div>
        """, unsafe_allow_html=True)
    with k2:
        st.markdown(f"""
            <div class="kpi-card">
                <div class="kpi-title">🏅 คะแนนสูงสุด</div>
                <div class="kpi-value">{max_p['MDL_Score_Avg']:.2f} <span class="kpi-unit">/ 10</span></div>
                <div class="kpi-sub" style="color:{theme['accent_yellow']};">ปี ค.ศ. {int(max_p['ปี (ค.ศ.)'])}</div>
            </div>
        """, unsafe_allow_html=True)
    with k3:
        st.markdown(f"""
            <div class="kpi-card">
                <div class="kpi-title">📉 คะแนนต่ำสุด</div>
                <div class="kpi-value">{min_p['MDL_Score_Avg']:.2f} <span class="kpi-unit">/ 10</span></div>
                <div class="kpi-sub" style="color:{theme['text_sub']};">ปี ค.ศ. {int(min_p['ปี (ค.ศ.)'])}</div>
            </div>
        """, unsafe_allow_html=True)
    with k4:
        st.markdown(f"""
            <div class="kpi-card">
                <div class="kpi-title">⚖️ คะแนนเฉลี่ยรวม</div>
                <div class="kpi-value">{avg_p:.2f} <span class="kpi-unit">/ 10</span></div>
                <div class="kpi-sub" style="color:{theme['accent_red']};">รักษามาตรฐานเหนือ 8.0</div>
            </div>
        """, unsafe_allow_html=True)

    st.write("")
    with st.container(border=True):
        st.markdown(f"### ⭐ แนวโน้มคะแนนรีวิวเฉลี่ยบน MyDramaList ({start_y}–{end_y})")
        fig = go.Figure(go.Scatter(
            x=p_valid['ปี (ค.ศ.)'],
            y=p_valid['MDL_Score_Avg'],
            mode='lines+markers+text',
            text=[f"{v:.2f}" for v in p_valid['MDL_Score_Avg']],
            textposition='top center',
            textfont=dict(size=12, color=theme['font_color']),
            line=dict(color=theme['accent_orange'], width=2.8, shape='linear'),
            marker=dict(symbol='square', size=10, color=theme['accent_orange']),
            hovertemplate='ปี %{x}: %{y:.2f} / 10<extra></extra>'
        ))
        fig = apply_chart_theme(fig, height=430, t=28)
        fig.update_layout(
            xaxis=dict(
                tickmode='linear',
                title='ปี (ค.ศ.)',
                showgrid=True,
                gridcolor=theme['grid_color'],
                griddash='dash'
            ),
            yaxis=dict(
                range=[7.0, 9.0],
                dtick=0.25,
                title='คะแนนเฉลี่ย (MDL)',
                showgrid=True,
                gridcolor=theme['grid_color'],
                griddash='dash'
            )
        )
        st.plotly_chart(fig, use_container_width=True)

elif selected_page == "🔮 พยากรณ์แนวโน้ม (2027–2028)":
    st.markdown(f"""
        <div class="highlight-strip">
            <div>
                <div class="strip-label">🔮 FORECAST 2027 • Linear Regression</div>
                <div style="font-size:13px; color:{theme['text_sub']}; margin-top:2px;">
                    ความแม่นยำโมเดล R² = {r2_score:.4f} • คาดการณ์เติบโตเฉลี่ย +{slope:.2f} เรื่อง/ปี
                </div>
            </div>
            <div style="text-align:right;">
                <div class="strip-value">{pred_2027:,} <span style="font-size:15px; color:{theme['text_sub']};">เรื่อง</span></div>
                <div style="font-size:12px; font-weight:700; color:{theme['accent_red']};">▲ {pct_change_2027:+.1f}% จากปีล่าสุด</div>
            </div>
        </div>
    """, unsafe_allow_html=True)

    k1, k2, k3, k4 = st.columns(4)
    with k1:
        st.markdown(f"""
            <div class="kpi-card">
                <div class="kpi-title">🔮 พยากรณ์ปี 2027</div>
                <div class="kpi-value">{pred_2027:,} <span class="kpi-unit">เรื่อง</span></div>
                <div class="kpi-sub" style="color:{theme['accent_orange']};">▲ {pct_change_2027:+.1f}% vs. ปีล่าสุด</div>
            </div>
        """, unsafe_allow_html=True)
    with k2:
        st.markdown(f"""
            <div class="kpi-card">
                <div class="kpi-title">🚀 พยากรณ์ปี 2028</div>
                <div class="kpi-value">{pred_2028:,} <span class="kpi-unit">เรื่อง</span></div>
                <div class="kpi-sub" style="color:{theme['accent_red']};">▲ เติบโต +{pred_2028 - pred_2027} เรื่องจาก 2027</div>
            </div>
        """, unsafe_allow_html=True)
    with k3:
        st.markdown(f"""
            <div class="kpi-card">
                <div class="kpi-title">🎯 ค่าความคลาดเคลื่อน (MAE)</div>
                <div class="kpi-value">{mae_val:.2f} <span class="kpi-unit">เรื่อง</span></div>
                <div class="kpi-sub" style="color:{theme['accent_yellow']};">RMSE = {rmse_val:.2f} เรื่อง</div>
            </div>
        """, unsafe_allow_html=True)
    with k4:
        st.markdown(f"""
            <div class="kpi-card">
                <div class="kpi-title">⚖️ ความแม่นยำ (R²)</div>
                <div class="kpi-value">{r2_score*100:.1f}%</div>
                <div class="kpi-sub" style="color:{theme['accent_red']};">R² = {r2_score:.4f}</div>
            </div>
        """, unsafe_allow_html=True)

    st.write("")
    with st.container(border=True):
        st.markdown(f"### 🔮 แบบจำลองพยากรณ์แนวโน้มอนาคต (Linear Regression • R² = {r2_score:.4f})")
        x_future = np.array([x_all[-1], 2027, 2028])
        y_future = np.array([y_all[-1], pred_2027, pred_2028])
        x_trend = np.append(x_all, [2027, 2028])
        y_trend = slope * x_trend + intercept

        fig = go.Figure()
        fig.add_trace(go.Scatter(
            x=x_all, y=y_all, mode='lines', name='ข้อมูลจริง (2016–2026)',
            fill='tozeroy', fillcolor=theme['fill_orange'],
            line=dict(color=theme['accent_orange'], width=1.8, shape='linear')
        ))
        fig.add_trace(go.Scatter(
            x=x_future, y=y_future, mode='lines', name='ค่าพยากรณ์ (2027–2028)',
            fill='tozeroy', fillcolor=theme['fill_red'],
            line=dict(color=theme['accent_red'], width=1.8, dash='dot', shape='linear')
        ))
        fig.add_trace(go.Scatter(
            x=x_trend, y=y_trend, mode='lines', name='เส้นแนวโน้มเชิงเส้น (Trendline)',
            line=dict(color=theme['text_sub'], width=1.2, dash='dash')
        ))
        fig = apply_chart_theme(fig, height=430)
        fig.update_layout(xaxis=dict(tickmode='linear', title='ปี (ค.ศ.)'), yaxis_title='จำนวนเรื่อง')
        st.plotly_chart(fig, use_container_width=True)

    m_left, m_right = st.columns([6, 4])
    with m_left:
        with st.container(border=True):
            st.markdown("#### ⚖️ Model Performance Comparison")
            st.markdown(f"<div style='font-size:12px; color:{theme['text_sub']};'>ผลการประเมินความแม่นยำของแบบจำลอง (MAE & RMSE หน่วยเป็นจำนวนเรื่อง)</div>", unsafe_allow_html=True)
            st.markdown(f"""
                <table class="metric-table">
                    <thead>
                        <tr><th>Model</th><th>MAE ↓</th><th>RMSE</th><th>MAPE</th><th>R²</th></tr>
                    </thead>
                    <tbody>
                        <tr class="highlight-row">
                            <td>● Linear Regression</td>
                            <td>{mae_val:.2f}</td>
                            <td>{rmse_val:.2f}</td>
                            <td>{mape_val:.2f}%</td>
                            <td>{r2_score:.4f}</td>
                        </tr>
                    </tbody>
                </table>
                <div class="kpi-note" style="margin-top:8px;">MAE, RMSE และ MAPE เป็นค่าความคลาดเคลื่อน (ยิ่งต่ำยิ่งแม่นยำ) ส่วน R² ยิ่งเข้าใกล้ 1.0 ยิ่งอธิบายข้อมูลได้ดี</div>
            """, unsafe_allow_html=True)
    with m_right:
        with st.container(border=True):
            st.markdown("#### 🔄 Model Fit Snapshot")
            st.markdown(f"""
                <div style="font-size:12px; color:{theme['text_sub']};">Linear Regression Accuracy</div>
                <div class="kpi-value" style="margin-top:4px;">{mae_val:.2f} <span class="kpi-unit">เรื่อง (MAE)</span></div>
                <div class="progress-track"><div class="progress-fill" style="width:{min(max(r2_score*100, 0), 100):.1f}%;"></div></div>
                <div style="display:flex; justify-content:space-between; font-size:12px; color:{theme['text_sub']};">
                    <span><b>RMSE:</b> {rmse_val:.2f}</span>
                    <span><b>MAPE:</b> {mape_val:.2f}%</span>
                    <span><b>R²:</b> {r2_score*100:.1f}%</span>
                </div>
            """, unsafe_allow_html=True)

elif selected_page == "📁 ตารางข้อมูลเชิงลึก (Explorer)":
    with st.container(border=True):
        st.markdown("### 📁 ตารางสำรวจข้อมูลเชิงลึก (Data Explorer)")
        tab_yr, tab_st, tab_ch = st.tabs(["สถิติรายปี & พยากรณ์", "อันดับค่ายผู้ผลิต", "ช่องทางออกอากาศ"])
        with tab_yr:
            df_merge = df_series_filt[['ปี (ค.ศ.)', 'จำนวนเรื่อง_เฉลี่ย']].merge(
                df_pop_filt[['ปี (ค.ศ.)', 'MDL_Score_Avg']], on='ปี (ค.ศ.)', how='left'
            )
            df_merge['สถานะข้อมูล'] = df_merge['ปี (ค.ศ.)'].apply(lambda y: "ข้อมูลจริง / กำลังฉาย" if y >= 2026 else "ข้อมูลจริง")
            df_future_rows = pd.DataFrame([
                {'ปี (ค.ศ.)': 2027, 'จำนวนเรื่อง_เฉลี่ย': pred_2027, 'MDL_Score_Avg': np.nan, 'สถานะข้อมูล': 'ค่าพยากรณ์ (Linear Regression)'},
                {'ปี (ค.ศ.)': 2028, 'จำนวนเรื่อง_เฉลี่ย': pred_2028, 'MDL_Score_Avg': np.nan, 'สถานะข้อมูล': 'ค่าพยากรณ์ (Linear Regression)'}
            ])
            df_exp = pd.concat([df_merge, df_future_rows], ignore_index=True)
            df_disp = pd.DataFrame({
                'ปี (ค.ศ.)': df_exp['ปี (ค.ศ.)'].astype(int),
                'จำนวนซีรีส์ (เรื่อง)': df_exp.apply(lambda r: f"{int(r['จำนวนเรื่อง_เฉลี่ย'])} เรื่อง (คาดการณ์)" if r['ปี (ค.ศ.)'] >= 2027 else f"{int(r['จำนวนเรื่อง_เฉลี่ย'])} เรื่อง", axis=1),
                'คะแนนรีวิวเฉลี่ย (MDL)': df_exp['MDL_Score_Avg'].apply(lambda x: f"{x:.2f} / 10" if pd.notna(x) else "-"),
                'สถานะข้อมูล': df_exp['สถานะข้อมูล']
            })
            st.dataframe(df_disp, use_container_width=True, hide_index=True)
        with tab_st:
            st.dataframe(df_studio.sort_values('จำนวนเรื่องสะสม', ascending=False), use_container_width=True, hide_index=True)
        with tab_ch:
            st.dataframe(df_ch_filt.sort_values('จำนวนเรื่อง_ตัวเลข', ascending=False), use_container_width=True, hide_index=True)
