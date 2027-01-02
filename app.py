import streamlit as st
import pandas as pd
import numpy as np
import re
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
        "bg_app": "#120D0C",           # พื้นหลังหลัก (มืดอมน้ำตาลแดง)
        "bg_sidebar": "#1D110F",       # แถบซ้ายเข้มสไตล์โรงหนัง
        "bg_card": "#1E1614",          # การ์ด
        "bg_card_alt": "#2A1E1A",      # กล่องรอง
        "border": "#422B24",
        "text_main": "#FFF7ED",        # ตัวอักษรหลัก (ครีมสว่าง)
        "text_sub": "#D6BFA9",         # ตัวอักษรรอง
        "accent_red": "#EF4444",       # แดง
        "accent_orange": "#F97316",    # ส้ม
        "accent_yellow": "#FACC15",    # เหลือง
        "hero_strip": "linear-gradient(90deg, #3B1810 0%, #2C1512 100%)",
        "hero_border": "#6B2E1E",
        "badge_bg": "#3A1D16",
        "badge_text": "#FDBA74",
        "plot_bg": "#1E1614",
        "grid_color": "#33231E",
        "font_color": "#FFF7ED",
        "shadow": "0 6px 20px rgba(0, 0, 0, 0.45)",
    }
else:
    theme = {
        "bg_app": "#FAF5EF",           # พื้นหลังหลัก (ครีมอุ่นสว่าง คล้ายภาพตัวอย่าง)
        "bg_sidebar": "#2E1510",       # แถบซ้ายสีแดงเลือดหมูเข้มอบอุ่น
        "bg_card": "#FFFFFF",          # การ์ดสีขาวสะอาด
        "bg_card_alt": "#FFF4E8",      # กล่องเน้นโทนส้มครีมอ่อน
        "border": "#ECD9C9",
        "text_main": "#2A1610",        # ตัวอักษรเข้มอ่านง่าย
        "text_sub": "#7C5E4E",         # ตัวอักษรรอง
        "accent_red": "#C81E1E",       # แดงคริมสัน
        "accent_orange": "#EA580C",    # ส้มสด
        "accent_yellow": "#D97706",    # เหลืองอำพัน/ทอง
        "hero_strip": "linear-gradient(90deg, #FFF3E0 0%, #FFE4D6 100%)",
        "hero_border": "#F5C4A1",
        "badge_bg": "#FEE2E2",
        "badge_text": "#991B1B",
        "plot_bg": "#FFFFFF",
        "grid_color": "#F3E6DC",
        "font_color": "#2A1610",
        "shadow": "0 4px 14px rgba(124, 45, 18, 0.06)",
    }

# ---------------------------------------------------------
# 3. Custom CSS จัดวางสไตล์ Editorial Dashboard + ภาพยนตร์
# ---------------------------------------------------------
st.markdown(f"""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Sarabun:wght@400;500;600;700;800&display=swap');

    .stApp {{
        background-color: {theme['bg_app']};
        color: {theme['text_main']};
        font-family: 'Sarabun', sans-serif;
    }}
    .stApp p, .stApp label, .stApp span, .stApp h1, .stApp h2, .stApp h3, .stMarkdown {{
        color: {theme['text_main']};
        font-family: 'Sarabun', sans-serif;
    }}

    /* ===== Sidebar Styling (แถบซ้ายมือสีเข้มตามภาพตัวอย่าง) ===== */
    section[data-testid="stSidebar"] {{
        background-color: {theme['bg_sidebar']} !important;
        border-right: 2px solid #4B231A;
    }}
    section[data-testid="stSidebar"] * {{
        color: #FDF2E9 !important;
    }}
    section[data-testid="stSidebar"] hr {{
        border-color: rgba(255, 224, 194, 0.18) !important;
    }}
    /* แต่งปุ่มเมนู Radio ใน Sidebar */
    section[data-testid="stSidebar"] div[role="radiogroup"] > label {{
        background-color: transparent;
        padding: 9px 12px;
        border-radius: 10px;
        margin-bottom: 4px;
        transition: all 0.2s ease;
        border: 1px solid transparent;
    }}
    section[data-testid="stSidebar"] div[role="radiogroup"] > label:hover {{
        background-color: rgba(249, 115, 22, 0.18);
        border-color: rgba(250, 204, 21, 0.25);
    }}
    section[data-testid="stSidebar"] div[role="radiogroup"] > label:has(input:checked) {{
        background: linear-gradient(90deg, rgba(200,30,30,0.55) 0%, rgba(234,88,12,0.35) 100%);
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

    /* ===== กล่อง Highlight Strip (เหมือนแถบ Forecast ในภาพตัวอย่าง) ===== */
    .highlight-strip {{
        background: {theme['hero_strip']};
        border: 1px solid {theme['hero_border']};
        border-radius: 16px;
        padding: 16px 22px;
        margin: 10px 0 16px 0;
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
    .kpi-title {{ font-size: 13px; color: {theme['text_sub']}; font-weight: 600; margin-bottom: 6px; }}
    .kpi-value {{ font-size: 28px; color: {theme['text_main']}; font-weight: 800; line-height: 1.2; }}
    .kpi-unit {{ font-size: 14px; color: {theme['text_sub']}; font-weight: 500; }}
    .kpi-sub {{ font-size: 12px; margin-top: 6px; font-weight: 600; }}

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
    .badge {{
        display: inline-block;
        padding: 3px 10px;
        border-radius: 12px;
        font-size: 12px;
        font-weight: 700;
        background-color: {theme['badge_bg']};
        color: {theme['badge_text']} !important;
    }}
    .cinema-art {{
        background: linear-gradient(135deg, #7F1D1D 0%, #EA580C 55%, #F59E0B 100%);
        border-radius: 18px;
        padding: 16px 20px;
        color: #FFFFFF !important;
        text-align: center;
        box-shadow: 0 8px 20px rgba(234, 88, 12, 0.25);
        border: 2px solid rgba(254, 240, 138, 0.45);
    }}
    .sidebar-info {{
        background-color: rgba(0, 0, 0, 0.22);
        border: 1px solid rgba(250, 204, 21, 0.22);
        border-radius: 12px;
        padding: 12px 14px;
        font-size: 12.5px;
        line-height: 1.65;
    }}
    .sidebar-info a {{
        color: #FCD34D !important;
        text-decoration: underline;
    }}
    .block-container {{ padding-top: 1.3rem; padding-bottom: 2rem; }}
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
# 5. สีประจำค่ายผู้ผลิต & คำนวณโมเดล Linear Regression
# ---------------------------------------------------------
def get_studio_color(name):
    name_upper = str(name).upper()
    if 'GMMTV' in name_upper: return '#DC2626'       # แดง
    elif 'WABI SABI' in name_upper: return '#EA580C' # ส้มเข้ม
    elif 'STAR HUNTER' in name_upper: return '#F59E0B' # เหลืองทอง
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
ss_res = np.sum((y_all - y_pred_train) ** 2)
ss_tot = np.sum((y_all - np.mean(y_all)) ** 2)
r2_score = 1 - (ss_res / ss_tot) if ss_tot != 0 else 0

pred_2027 = round(slope * 2027 + intercept)
pred_2028 = round(slope * 2028 + intercept)
last_year_val = y_all[-1] if len(y_all) > 0 else 1
pct_change_2027 = ((pred_2027 - last_year_val) / last_year_val) * 100

all_years = sorted(df_series['ปี (ค.ศ.)'].dropna().astype(int).unique().tolist())

# ฟังก์ชันตกแต่งกราฟ Plotly ให้เข้ากับธีมกลางวัน/กลางคืน
def apply_chart_theme(fig, height=400, t=28, r=16):
    fig.update_layout(
        height=height,
        margin=dict(l=12, r=r, t=t, b=12),
        plot_bgcolor=theme['plot_bg'],
        paper_bgcolor=theme['plot_bg'],
        font=dict(color=theme['font_color'], family='Sarabun, sans-serif', size=13),
        legend=dict(
            orientation="h", yanchor="bottom", y=1.02, xanchor="center", x=0.5,
            font=dict(color=theme['font_color'])
        ),
        xaxis=dict(gridcolor=theme['grid_color'], zerolinecolor=theme['grid_color']),
        yaxis=dict(gridcolor=theme['grid_color'], zerolinecolor=theme['grid_color']),
    )
    return fig

# ---------------------------------------------------------
# 6. แถบเมนูด้านซ้าย (Sidebar) — เลือกกราฟ + ข้อมูลผู้จัดทำ + แหล่งที่มา
# ---------------------------------------------------------
with st.sidebar:
    st.markdown("""
        <div style="text-align:center; padding: 10px 4px 6px 4px;">
            <div style="font-size:40px; margin-bottom:2px;">🎞️</div>
            <div style="font-size:18px; font-weight:800; letter-spacing:0.6px; color:#FACC15 !important;">
                THE RISE OF THAI BL
            </div>
            <div style="font-size:12px; color:#FDBA74 !important;">
                🎬 Cinema & Series Analytics
            </div>
        </div>
    """, unsafe_allow_html=True)

    st.divider()

    st.markdown("<div style='font-size:12px; color:#FDBA74 !important; font-weight:700; margin-bottom:6px;'>📊 เมนูเลือกกราฟที่ต้องการดู</div>", unsafe_allow_html=True)

    menu_items = [
        "🏠 ภาพรวม (Overview)",
        "📈 1. จำนวนซีรีส์รายปี",
        "🏆 2. อันดับค่ายผู้ผลิต (Top Studios)",
        "📺 3. ช่องทางและแพลตฟอร์ม",
        "⭐ 4. คะแนนรีวิว (MyDramaList)",
        "👥 5. จำนวนผู้ชมเฉลี่ย (Watchers)",
        "🔮 6. พยากรณ์แนวโน้ม (2027–2028)",
        "📁 ตารางข้อมูลเชิงลึก (Explorer)",
    ]
    selected_page = st.radio("เลือกหน้า", menu_items, label_visibility="collapsed")

    st.divider()

    # กล่องข้อมูลผู้จัดทำ (ล่างสุดของแถบซ้ายมือ)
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

    # กล่องแหล่งที่มาของข้อมูล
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
# 7. แถบบนสุดของพื้นที่หลัก (Breadcrumb + สวิตช์ Theme)
# ---------------------------------------------------------
top_left, top_right = st.columns([7.5, 2.5])
with top_left:
    st.markdown(f"""
        <div style="font-size:13px; color:{theme['text_sub']}; padding-top:6px;">
            🎬 The Rise of Thai BL &nbsp;•&nbsp; <b style="color:{theme['accent_orange']};">{selected_page}</b>
        </div>
    """, unsafe_allow_html=True)
with top_right:
    mode_text = "Theme: กลางคืนมืด 🌙" if st.session_state.dark_mode else "Theme: กลางวันสว่าง ☀️"
    st.toggle(mode_text, value=st.session_state.dark_mode, on_change=toggle_theme, key="theme_switch")

# ---------------------------------------------------------
# 8. ส่วนหัว Hero Header + ภาพตกแต่งสไตล์ภาพยนตร์ (เหมือนมุมขวาบนภาพตัวอย่าง)
# ---------------------------------------------------------
h_text, h_art = st.columns([7.2, 2.8])
with h_text:
    st.markdown(f"""
        <div style="padding: 4px 0 8px 0;">
            <div style="font-size:12px; font-weight:700; color:{theme['accent_red']}; letter-spacing:1px;">
                MINI PROJECT 1 • DATA VISUALIZATION & ANALYTICS
            </div>
            <div style="font-size:36px; font-weight:800; color:{theme['text_main']}; line-height:1.15; margin:4px 0;">
                The Rise of Thai BL 🎬
            </div>
            <div style="font-size:15px; color:{theme['text_sub']};">
                แดชบอร์ดวิเคราะห์การเติบโตของอุตสาหกรรมซีรีส์วายไทย 5 มิติ และแบบจำลองพยากรณ์อนาคต ({all_years[0]}–2028)
            </div>
        </div>
    """, unsafe_allow_html=True)
with h_art:
    st.markdown("""
        <div class="cinema-art">
            <div style="font-size:38px; line-height:1.1;">🍿🎬🎞️</div>
            <div style="font-size:13px; font-weight:800; margin-top:4px; color:#FEF08A !important;">THAI BL CINEMA ERA</div>
            <div style="font-size:11px; color:#FFF7ED !important;">Soft Power • Streaming • Global</div>
        </div>
    """, unsafe_allow_html=True)

# ตัวกรองช่วงปีขนาดกะทัดรัด (ใช้ได้ทุกหน้า)
with st.container(border=True):
    f1, f2, f3, f4 = st.columns([2.2, 2.2, 2.6, 2.0])
    with f1:
        start_y = st.selectbox("📅 ปีเริ่มต้น", all_years, index=0, format_func=lambda x: f"ค.ศ. {x}")
    with f2:
        end_y = st.selectbox("📅 ปีสิ้นสุด", all_years, index=len(all_years)-1, format_func=lambda x: f"ค.ศ. {x}")
    with f3:
        ch_type = st.selectbox("📺 ประเภทช่องทาง", ["ทั้งหมด (ออนไลน์ & ทีวีดิจิทัล)", "ออนไลน์", "ทีวีดิจิทัล"])
    with f4:
        csv_data = df_series.to_csv(index=False).encode('utf-8-sig')
        st.write("")
        st.download_button("📥 ดาวน์โหลด CSV", data=csv_data, file_name="thaibl_series_data.csv", mime="text/csv", use_container_width=True, type="primary")

if start_y > end_y:
    start_y, end_y = end_y, start_y

# กรองข้อมูลตามตัวเลือก
df_series_filt = df_series[(df_series['ปี (ค.ศ.)'] >= start_y) & (df_series['ปี (ค.ศ.)'] <= end_y)].sort_values('ปี (ค.ศ.)')
df_pop_filt = df_pop[(df_pop['ปี (ค.ศ.)'] >= start_y) & (df_pop['ปี (ค.ศ.)'] <= end_y)].sort_values('ปี (ค.ศ.)')
df_view_filt = df_viewers[(df_viewers['ปี (ค.ศ.)'] >= start_y) & (df_viewers['ปี (ค.ศ.)'] <= end_y)].sort_values('ปี (ค.ศ.)')

df_ch_filt = df_channel.copy()
if ch_type != "ทั้งหมด (ออนไลน์ & ทีวีดิจิทัล)":
    df_ch_filt = df_ch_filt[df_ch_filt['ประเภทช่องทาง'].astype(str).str.contains(ch_type)]
df_ch_filt = df_ch_filt.sort_values('จำนวนเรื่อง_ตัวเลข', ascending=True).tail(10)

# ค่า KPI หลัก
total_series = df_series_filt['จำนวนเรื่อง_เฉลี่ย'].sum()
top_studio_row = df_studio.sort_values('จำนวนเรื่องสะสม', ascending=False).iloc[0]
max_pop_row = df_pop_filt.loc[df_pop_filt['MDL_Score_Avg'].idxmax()] if not df_pop_filt.empty and df_pop_filt['MDL_Score_Avg'].notna().any() else None
max_score_val = f"{max_pop_row['MDL_Score_Avg']:.2f}" if max_pop_row is not None else "N/A"
max_score_yr = int(max_pop_row['ปี (ค.ศ.)']) if max_pop_row is not None else "-"

# ---------------------------------------------------------
# 9. แสดงผลตามเมนูที่เลือกจากแถบซ้ายมือ
# ---------------------------------------------------------

# === หน้าภาพรวม (Overview) ===
if selected_page == "🏠 ภาพรวม (Overview)":
    # แถบ Highlight Forecast แบบภาพตัวอย่าง
    st.markdown(f"""
        <div class="highlight-strip">
            <div>
                <div class="strip-label">🔮 พยากรณ์จำนวนซีรีส์ปี 2027 (Linear Regression)</div>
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

    # KPI 4 ใบ (เหมือนแถว 4 การ์ดในภาพตัวอย่าง)
    k1, k2, k3, k4 = st.columns(4)
    with k1:
        st.markdown(f"""
            <div class="kpi-card" style="border-top: 4px solid {theme['accent_red']};">
                <div class="kpi-title">📊 จำนวนซีรีส์รวม ({start_y}–{end_y})</div>
                <div class="kpi-value">{total_series:,.0f} <span class="kpi-unit">เรื่อง</span></div>
                <div class="kpi-sub" style="color:{theme['accent_red']};">▲ เติบโตเฉลี่ย +{slope:.2f} เรื่อง/ปี</div>
            </div>
        """, unsafe_allow_html=True)
    with k2:
        st.markdown(f"""
            <div class="kpi-card" style="border-top: 4px solid {theme['accent_orange']};">
                <div class="kpi-title">🏆 ค่ายผู้นำตลาดอันดับ 1</div>
                <div class="kpi-value">{top_studio_row['ค่ายผู้ผลิต']}</div>
                <div class="kpi-sub" style="color:{theme['accent_orange']};">สะสมสูงสุด {int(top_studio_row['จำนวนเรื่องสะสม'])} เรื่อง</div>
            </div>
        """, unsafe_allow_html=True)
    with k3:
        st.markdown(f"""
            <div class="kpi-card" style="border-top: 4px solid {theme['accent_yellow']};">
                <div class="kpi-title">⭐ คะแนนรีวิวเฉลี่ยสูงสุด</div>
                <div class="kpi-value">{max_score_val} <span class="kpi-unit">/ 10</span></div>
                <div class="kpi-sub" style="color:{theme['accent_yellow']};">สูงสุดในปี ค.ศ. {max_score_yr} (MDL)</div>
            </div>
        """, unsafe_allow_html=True)
    with k4:
        st.markdown(f"""
            <div class="kpi-card" style="border-top: 4px solid #DC2626;">
                <div class="kpi-title">🚀 ค่าพยากรณ์ปี 2028</div>
                <div class="kpi-value">{pred_2028:,} <span class="kpi-unit">เรื่อง</span></div>
                <div class="kpi-sub" style="color:#DC2626;">แนวโน้มขยายตัวต่อเนื่อง</div>
            </div>
        """, unsafe_allow_html=True)

    st.write("")

    # กราฟแนวโน้มหลักด้านล่าง (เหมือนภาพตัวอย่าง)
    with st.container(border=True):
        st.markdown(f"""
            <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:6px;">
                <div>
                    <div style="font-size:17px; font-weight:800; color:{theme['text_main']};">📈 แนวโน้มการเติบโตของซีรีส์ Thai BL ({start_y}–{end_y})</div>
                    <div style="font-size:12px; color:{theme['text_sub']};">กดเลือกกราฟแต่ละมิติได้ที่แถบเมนูด้านซ้ายเพื่อดูกราฟขนาดใหญ่พร้อมคำอธิบายเชิงลึก</div>
                </div>
                <span class="badge">มิติที่ 1</span>
            </div>
        """, unsafe_allow_html=True)
        fig = go.Figure()
        fig.add_trace(go.Bar(
            x=df_series_filt['ปี (ค.ศ.)'], y=df_series_filt['จำนวนเรื่อง_เฉลี่ย'],
            name='จำนวนซีรีส์ (เรื่อง)', marker_color=theme['accent_orange'],
            hovertemplate='ปี %{x}: %{y:.0f} เรื่อง<extra></extra>'
        ))
        fig.add_trace(go.Scatter(
            x=df_series_filt['ปี (ค.ศ.)'], y=df_series_filt['จำนวนเรื่อง_เฉลี่ย'],
            name='เส้นแนวโน้ม', mode='lines+markers',
            line=dict(color=theme['accent_red'], width=3, shape='spline'),
            marker=dict(size=8, color=theme['accent_yellow'], line=dict(color=theme['accent_red'], width=2))
        ))
        fig = apply_chart_theme(fig, height=360)
        fig.update_layout(xaxis=dict(tickmode='linear'), yaxis_title='จำนวนเรื่อง')
        st.plotly_chart(fig, use_container_width=True)

# === กราฟที่ 1: จำนวนซีรีส์รายปี ===
elif selected_page == "📈 1. จำนวนซีรีส์รายปี":
    with st.container(border=True):
        st.markdown(f"### 📈 1. การเติบโตของจำนวนซีรีส์ Thai BL รายปี ({start_y}–{end_y})")
        fig = go.Figure()
        fig.add_trace(go.Bar(
            x=df_series_filt['ปี (ค.ศ.)'], y=df_series_filt['จำนวนเรื่อง_เฉลี่ย'],
            name='จำนวนซีรีส์ (เรื่อง)', marker_color=theme['accent_orange'],
            hovertemplate='ปี %{x}: %{y:.0f} เรื่อง<extra></extra>'
        ))
        fig.add_trace(go.Scatter(
            x=df_series_filt['ปี (ค.ศ.)'], y=df_series_filt['จำนวนเรื่อง_เฉลี่ย'],
            name='เส้นแนวโน้ม', mode='lines+markers',
            line=dict(color=theme['accent_red'], width=3, shape='spline'),
            marker=dict(size=9, color=theme['accent_yellow'], line=dict(color=theme['accent_red'], width=2))
        ))
        fig = apply_chart_theme(fig, height=430)
        fig.update_layout(xaxis=dict(tickmode='linear'), yaxis_title='จำนวนเรื่อง')
        st.plotly_chart(fig, use_container_width=True)
        st.markdown(f"""
            <div class="insight-box">
                <b>💡 คำอธิบายกราฟ:</b> ปริมาณการผลิตซีรีส์วายไทยเติบโตอย่างก้าวกระโดดในช่วงปี 2020–2022 และยังคงขยายตัวต่อเนื่องจนแตะระดับสูงสุดในปี 2025–2026 รวมทั้งสิ้น <b>{total_series:,.0f} เรื่อง</b> ในช่วงปีที่เลือก (เติบโตเฉลี่ย <b>+{slope:.2f} เรื่อง/ปี</b>)
            </div>
        """, unsafe_allow_html=True)

# === กราฟที่ 2: อันดับค่ายผู้ผลิต ===
elif selected_page == "🏆 2. อันดับค่ายผู้ผลิต (Top Studios)":
    with st.container(border=True):
        top_n = st.slider("เลือกจำนวนอันดับค่ายที่ต้องการแสดง", min_value=5, max_value=15, value=10)
        df_st_filt = df_studio.sort_values('จำนวนเรื่องสะสม', ascending=False).head(top_n).sort_values('จำนวนเรื่องสะสม', ascending=True)
        st.markdown(f"### 🏆 2. อันดับค่ายผู้ผลิตซีรีส์ Thai BL (Top {top_n})")
        fig = go.Figure(go.Bar(
            x=df_st_filt['จำนวนเรื่องสะสม'], y=df_st_filt['ค่ายผู้ผลิต'],
            orientation='h', marker_color=[get_studio_color(x) for x in df_st_filt['ค่ายผู้ผลิต']],
            hovertemplate='%{y}: %{x:.0f} เรื่อง<extra></extra>'
        ))
        fig = apply_chart_theme(fig, height=450, t=16)
        fig.update_layout(xaxis_title='จำนวนเรื่องสะสม')
        st.plotly_chart(fig, use_container_width=True)
        st.markdown(f"""
            <div class="insight-box">
                <b>💡 คำอธิบายกราฟ:</b> ตลาดมีค่ายผู้ผลิตหลากหลาย แต่ <b>{top_studio_row['ค่ายผู้ผลิต']}</b> เป็นผู้นำตลาดอันดับ 1 ด้วยจำนวนสะสม <b>{int(top_studio_row['จำนวนเรื่องสะสม'])} เรื่อง</b> ขับเคลื่อนมาตรฐานการผลิตและการขยายฐานแฟนคลับสู่ต่างประเทศ
            </div>
        """, unsafe_allow_html=True)

# === กราฟที่ 3: ช่องทางและแพลตฟอร์ม ===
elif selected_page == "📺 3. ช่องทางและแพลตฟอร์ม":
    with st.container(border=True):
        st.markdown("### 📺 3. จำนวนซีรีส์แยกตามช่องทาง / แพลตฟอร์มออกอากาศ")
        ch_colors = [theme['accent_red'] if 'ออนไลน์' in str(x) else theme['accent_yellow'] for x in df_ch_filt['ประเภทช่องทาง']]
        fig = go.Figure(go.Bar(
            x=df_ch_filt['จำนวนเรื่อง_ตัวเลข'], y=df_ch_filt['ชื่อแพลตฟอร์ม / ช่อง'],
            orientation='h', marker_color=ch_colors,
            hovertemplate='%{y}: %{x:.0f} เรื่อง<extra></extra>'
        ))
        fig = apply_chart_theme(fig, height=440, t=16)
        fig.update_layout(xaxis_title='จำนวนเรื่องที่ฉาย')
        st.plotly_chart(fig, use_container_width=True)
        st.markdown(f"""
            <div class="insight-box">
                <b>💡 คำอธิบายกราฟ:</b> แพลตฟอร์ม <b style="color:{theme['accent_red']};">● ออนไลน์</b> (YouTube, iQIYI, WeTV ฯลฯ) มีบทบาทนำเหนือ <b style="color:{theme['accent_yellow']};">● ทีวีดิจิทัล</b> ช่วยทลายข้อจำกัดด้านเวลาและสถานที่ ทำให้ผู้ชมทั่วโลกเข้าถึงซีรีส์ไทยได้พร้อมกัน
            </div>
        """, unsafe_allow_html=True)

# === กราฟที่ 4: คะแนนรีวิว (MyDramaList) ===
elif selected_page == "⭐ 4. คะแนนรีวิว (MyDramaList)":
    with st.container(border=True):
        st.markdown(f"### ⭐ 4. แนวโน้มคะแนนรีวิวเฉลี่ยบน MyDramaList ({start_y}–{end_y})")
        df_pop_plot = df_pop_filt.dropna(subset=['MDL_Score_Avg'])
        fig = go.Figure(go.Scatter(
            x=df_pop_plot['ปี (ค.ศ.)'], y=df_pop_plot['MDL_Score_Avg'],
            mode='lines+markers', fill='tozeroy',
            fillcolor='rgba(245, 158, 11, 0.16)',
            line=dict(color=theme['accent_yellow'], width=3, shape='spline'),
            marker=dict(size=9, color=theme['accent_red'], line=dict(color='#FFFFFF', width=1.5)),
            hovertemplate='ปี %{x}: %{y:.2f} / 10<extra></extra>'
        ))
        fig = apply_chart_theme(fig, height=420, t=16)
        fig.update_layout(xaxis=dict(tickmode='linear'), yaxis=dict(range=[7.5, 9.2], title='คะแนน (เต็ม 10)'))
        st.plotly_chart(fig, use_container_width=True)
        st.markdown(f"""
            <div class="insight-box">
                <b>💡 คำอธิบายกราฟ:</b> คะแนนรีวิวเฉลี่ยรักษามาตรฐานเหนือระดับ 8.0/10 มาอย่างต่อเนื่อง และทำสถิติสูงสุดที่ <b>{max_score_val}/10</b> ในปี ค.ศ. <b>{max_score_yr}</b> สะท้อนถึงคุณภาพบท การแสดง และงานโปรดักชันที่สูงขึ้น
            </div>
        """, unsafe_allow_html=True)

# === กราฟที่ 5: จำนวนผู้ชมเฉลี่ย (Watchers) ===
elif selected_page == "👥 5. จำนวนผู้ชมเฉลี่ย (Watchers)":
    with st.container(border=True):
        st.markdown(f"### 👥 5. แนวโน้มจำนวนผู้ชมเฉลี่ยต่อเรื่อง (Watchers Avg) ({start_y}–{end_y})")
        df_view_plot = df_view_filt.dropna(subset=['Watchers_Avg'])
        fig = go.Figure(go.Scatter(
            x=df_view_plot['ปี (ค.ศ.)'], y=df_view_plot['Watchers_Avg'],
            mode='lines+markers', fill='tozeroy',
            fillcolor='rgba(234, 88, 12, 0.16)',
            line=dict(color=theme['accent_orange'], width=3, shape='spline'),
            marker=dict(size=9, color=theme['accent_red'], line=dict(color='#FFFFFF', width=1.5)),
            hovertemplate='ปี %{x}: %{y:,.0f} บัญชี<extra></extra>'
        ))
        fig = apply_chart_theme(fig, height=420, t=16)
        fig.update_layout(xaxis=dict(tickmode='linear'), yaxis_title='จำนวนบัญชี (Watchers)')
        st.plotly_chart(fig, use_container_width=True)
        st.markdown("""
            <div class="insight-box">
                <b>💡 คำอธิบายกราฟ:</b> ยอดผู้ติดตามเฉลี่ย (Watchers) พุ่งสูงสุดช่วงปี 2020 จากกระแสการรับชมออนไลน์ช่วงโควิด-19 และแม้จำนวนเรื่องในตลาดจะเพิ่มขึ้นมากในปีหลัง ๆ แต่ยังคงรักษาระดับฐานผู้ชมเฉลี่ยต่อเรื่องได้อย่างมั่นคง
            </div>
        """, unsafe_allow_html=True)

# === กราฟที่ 6: พยากรณ์แนวโน้ม 2027-2028 ===
elif selected_page == "🔮 6. พยากรณ์แนวโน้ม (2027–2028)":
    with st.container(border=True):
        st.markdown(f"### 🔮 6. แบบจำลองพยากรณ์แนวโน้มอนาคต (Linear Regression • R² = {r2_score:.4f})")
        x_future = np.array([x_all[-1], 2027, 2028])
        y_future = np.array([y_all[-1], pred_2027, pred_2028])
        x_trend = np.append(x_all, [2027, 2028])
        y_trend = slope * x_trend + intercept

        fig = go.Figure()
        fig.add_trace(go.Scatter(
            x=x_all, y=y_all, mode='lines+markers', name='ข้อมูลจริง (2016–2026)',
            line=dict(color=theme['accent_yellow'], width=3), marker=dict(size=8, color=theme['accent_yellow'])
        ))
        fig.add_trace(go.Scatter(
            x=x_future, y=y_future, mode='lines+markers', name='ค่าพยากรณ์ (2027–2028)',
            line=dict(color=theme['accent_red'], width=3, dash='dot'),
            marker=dict(size=11, color=theme['accent_red'], symbol='diamond')
        ))
        fig.add_trace(go.Scatter(
            x=x_trend, y=y_trend, mode='lines', name='เส้นแนวโน้มเชิงเส้น (Trendline)',
            line=dict(color=theme['text_sub'], width=1.8, dash='dash')
        ))
        fig = apply_chart_theme(fig, height=430)
        fig.update_layout(xaxis=dict(tickmode='linear'), yaxis_title='จำนวนเรื่อง')
        st.plotly_chart(fig, use_container_width=True)
        st.markdown(f"""
            <div class="insight-box">
                <b>💡 คำอธิบายกราฟ:</b> แบบจำลอง <b>Linear Regression</b> อธิบายความแปรปรวนของข้อมูลได้ <b>{r2_score*100:.2f}%</b> โดยคาดการณ์ว่าอุตสาหกรรมซีรีส์วายไทยจะมีจำนวนประมาณ <b>{pred_2027} เรื่องในปี 2027</b> ({pct_change_2027:+.1f}%) และขยายตัวเป็น <b>{pred_2028} เรื่องในปี 2028</b>
            </div>
        """, unsafe_allow_html=True)

# === ตารางสำรวจข้อมูลเชิงลึก ===
elif selected_page == "📁 ตารางข้อมูลเชิงลึก (Explorer)":
    with st.container(border=True):
        st.markdown("### 📁 ตารางสำรวจข้อมูลเชิงลึก (Data Explorer)")
        tab_yr, tab_st, tab_ch = st.tabs(["สถิติรายปี & พยากรณ์", "อันดับค่ายผู้ผลิต", "ช่องทางออกอากาศ"])
        with tab_yr:
            df_merge = df_series[['ปี (ค.ศ.)', 'จำนวนเรื่อง_เฉลี่ย']].merge(
                df_pop[['ปี (ค.ศ.)', 'MDL_Score_Avg']], on='ปี (ค.ศ.)', how='left'
            ).merge(
                df_viewers[['ปี (ค.ศ.)', 'Watchers_Avg']], on='ปี (ค.ศ.)', how='left'
            )
            df_merge['สถานะข้อมูล'] = df_merge['ปี (ค.ศ.)'].apply(lambda y: "ข้อมูลจริง / กำลังฉาย" if y >= 2026 else "ข้อมูลจริง")
            df_future_rows = pd.DataFrame([
                {'ปี (ค.ศ.)': 2027, 'จำนวนเรื่อง_เฉลี่ย': pred_2027, 'MDL_Score_Avg': np.nan, 'Watchers_Avg': np.nan, 'สถานะข้อมูล': 'ค่าพยากรณ์ (Linear Regression)'},
                {'ปี (ค.ศ.)': 2028, 'จำนวนเรื่อง_เฉลี่ย': pred_2028, 'MDL_Score_Avg': np.nan, 'Watchers_Avg': np.nan, 'สถานะข้อมูล': 'ค่าพยากรณ์ (Linear Regression)'}
            ])
            df_exp = pd.concat([df_merge, df_future_rows], ignore_index=True)
            df_disp = pd.DataFrame({
                'ปี (ค.ศ.)': df_exp['ปี (ค.ศ.)'].astype(int),
                'จำนวนซีรีส์ (เรื่อง)': df_exp.apply(lambda r: f"{int(r['จำนวนเรื่อง_เฉลี่ย'])} เรื่อง (คาดการณ์)" if r['ปี (ค.ศ.)'] >= 2027 else f"{int(r['จำนวนเรื่อง_เฉลี่ย'])} เรื่อง", axis=1),
                'คะแนนรีวิวเฉลี่ย (MDL)': df_exp['MDL_Score_Avg'].apply(lambda x: f"{x:.2f} / 10" if pd.notna(x) else "-"),
                'จำนวนผู้ชมเฉลี่ย (Watchers)': df_exp.apply(lambda r: "-" if r['ปี (ค.ศ.)'] >= 2027 else (f"{int(r['Watchers_Avg']):,} บัญชี" if pd.notna(r['Watchers_Avg']) else "รอสรุปผลสิ้นปี"), axis=1),
                'สถานะข้อมูล': df_exp['สถานะข้อมูล']
            })
            st.dataframe(df_disp, use_container_width=True, hide_index=True)
        with tab_st:
            st.dataframe(df_studio.sort_values('จำนวนเรื่องสะสม', ascending=False), use_container_width=True, hide_index=True)
        with tab_ch:
            st.dataframe(df_channel.sort_values('จำนวนเรื่อง_ตัวเลข', ascending=False), use_container_width=True, hide_index=True)
