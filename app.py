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
        "grid_color": "#F3E6DC",
        "font_color": "#2A1610",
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
# 5. สีประจำค่ายผู้ผลิต & คำนวณโมเดล Linear Regression + Metrics
# ---------------------------------------------------------
def get_studio_color(name):
    name_upper = str(name).upper()
    if 'GMMTV' in name_upper: return '#DC2626'
    elif 'WABI SABI' in name_upper: return '#EA580C'
    elif 'STAR HUNTER' in name_upper: return '#F59E0B'
    elif 'COPY A' in name_upper: return '#991B1B'
    elif 'ME MIND' in name_upper: return '#F97316'
    elif 'MFLOW' in name_upper: return '#FB923C'
    elif 'MANDEE' in name_upper or 'DOMUNDI' in name_upper: return '#EAB308'
    elif 'IDOL FACTORY' in name_upper: return '#B91C1C'
    elif 'BE ON CLOUD' in name_upper or 'CHANGE' in name_upper: return '#D97706'
    elif 'NADAO' in name_upper: return '#FBBF24'
    else: return '#FDBA74'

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
            gridcolor=theme['grid_color'],
            zerolinecolor=theme['grid_color'],
            tickfont=dict(color=theme['font_color'], size=12),
            title_font=dict(color=theme['font_color'], size=13)
        ),
        yaxis=dict(
            gridcolor=theme['grid_color'],
            zerolinecolor=theme['grid_color'],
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
# 6. แถบเมนูด้านซ้าย (Sidebar)
# ---------------------------------------------------------
with st.sidebar:
    st.markdown("""
        <div style="text-align:center; padding: 10px 4px 6px 4px;">
            <div style="font-size:38px; margin-bottom:2px;">🎞️🎬</div>
            <div style="font-size:18px; font-weight:800; letter-spacing:0.6px; color:#FACC15 !important;">
                THE RISE OF THAI BL
            </div>
            <div style="font-size:12px; color:#FDBA74 !important;">
                🍿🎟️ Cinema & Series Analytics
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
        st.markdown("<div style='text-align:right; font
