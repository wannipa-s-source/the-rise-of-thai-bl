import streamlit as st
import pandas as pd
import numpy as np
import re
import os
import urllib.request
import matplotlib.font_manager as fm
import matplotlib.pyplot as plt

# 1. ตั้งค่าหน้าเว็บ Streamlit
st.set_page_config(
    page_title="The Rise of Thai BL: 2016–2028 Analytics",
    page_icon="🎬",
    layout="wide"
)

# 2. โหลดฟอนต์ภาษาไทยอัตโนมัติ
@st.cache_resource
def setup_thai_font():
    font_path = "Sarabun-Regular.ttf"
    if not os.path.exists(font_path):
        url = "https://github.com/google/fonts/raw/main/ofl/sarabun/Sarabun-Regular.ttf"
        urllib.request.urlretrieve(url, font_path)
    fm.fontManager.addfont(font_path)
    plt.rcParams['font.family'] = 'Sarabun'
    plt.rcParams['font.size'] = 10

setup_thai_font()

# 3. ฟังก์ชันแปลงช่วงตัวเลขให้เป็นค่าเฉลี่ย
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

# 4. โหลดและเตรียมข้อมูลจาก thaibl_dataset.xlsx
@st.cache_data
def load_and_clean_data(file_path):
    xls = pd.ExcelFile(file_path)
    df_series  = pd.read_excel(xls, sheet_name='Series_Count')
    df_studio  = pd.read_excel(xls, sheet_name='Studios')
    df_channel = pd.read_excel(xls, sheet_name='Channels')
    df_pop     = pd.read_excel(xls, sheet_name='Popularity')
    df_viewers = pd.read_excel(xls, sheet_name='Viewership')

    # ล้างชื่อคอลัมน์ ลบแถวซ้ำ และลบคอลัมน์ชื่อซ้ำ
    cleaned_dfs = []
    for df in [df_series, df_studio, df_channel, df_pop, df_viewers]:
        df.columns = df.columns.str.replace('\n', '').str.strip()
        df = df.loc[:, ~df.columns.duplicated()].copy()
        df.drop_duplicates(inplace=True)
        cleaned_dfs.append(df)
    df_series, df_studio, df_channel, df_pop, df_viewers = cleaned_dfs

    df_series['จำนวนเรื่อง_เฉลี่ย'] = df_series['จำนวนเรื่อง'].apply(parse_range_to_mean)
    df_studio['จำนวนเรื่องสะสม'] = pd.to_numeric(df_studio['จำนวนเรื่องสะสม'], errors='coerce')
    df_channel['จำนวนเรื่อง_ตัวเลข'] = df_channel['จำนวนเรื่องที่ฉาย (ช่วง 10 ปีแรก)'].apply(parse_range_to_mean)
    df_pop['MDL_Score_Avg'] = df_pop['คะแนนรีวิวเฉลี่ยบน MDL (เต็ม 10)'].apply(parse_range_to_mean)
    df_viewers['Watchers_Avg'] = df_viewers['จำนวน Watchers เฉลี่ย(บัญชี)'].apply(parse_range_to_mean)

    # จัดกลุ่มประเภทช่องทางออกอากาศ (ออนไลน์ vs ทีวีดิจิทัล)
    def classify_channel(name):
        name_l = str(name).lower()
        tv_keywords = ['one', 'gmm25', 'gmm 25', 'ch3', 'ช่อง 3', 'ch7', 'ช่อง 7', 'ch8', 'ช่อง 8', 'mcot', 'amarintv', 'amarin', 'pptv', 'workpoint', 'thairath', 'true4u', 'tnn', 'tv']
        online_keywords = ['youtube', 'line', 'wetv', 'iqiyi', 'netflix', 'viu', 'ais', 'gagaoolala', 'viki', 'bilibili', 'mello', 'bugaboo', 'ch3plus']
        if any(k in name_l for k in online_keywords):
            return 'ออนไลน์'
        if any(k in name_l for k in tv_keywords):
            return 'ทีวีดิจิทัล'
        return 'ออนไลน์'

    ch_col = df_channel.columns[0]
    df_channel['ชื่อช่องทาง_แสดงผล'] = df_channel[ch_col].astype(str)
    df_channel['ประเภทช่องทาง'] = df_channel['ชื่อช่องทาง_แสดงผล'].apply(classify_channel)

    # รวมข้อมูลรายปี (Series + Popularity + Viewership)
    df_yearly = df_series[['ปี (ค.ศ.)', 'จำนวนเรื่อง_เฉลี่ย']].copy()
    df_yearly = df_yearly.merge(df_pop[['ปี (ค.ศ.)', 'MDL_Score_Avg']], on='ปี (ค.ศ.)', how='left')
    df_yearly = df_yearly.merge(df_viewers[['ปี (ค.ศ.)', 'Watchers_Avg']], on='ปี (ค.ศ.)', how='left')
    df_yearly['สถานะข้อมูล'] = 'ข้อมูลจริง'
    df_yearly = df_yearly.sort_values('ปี (ค.ศ.)').reset_index(drop=True)

    return df_yearly, df_studio, df_channel

def get_studio_color(name):
    name_upper = str(name).upper()
    if 'GMMTV' in name_upper: return '#4A6FA5'
    elif 'WABI SABI' in name_upper: return '#8E7AB5'
    elif 'COPY A' in name_upper: return '#4A4E54'
    elif 'MANDEE' in name_upper or 'DOMUNDI' in name_upper: return '#E08E6D'
    elif 'STAR HUNTER' in name_upper: return '#D4A3A9'
    elif '9NAA' in name_upper: return '#E2C068'
    elif 'TV THUNDER' in name_upper: return '#6B9080'
    elif 'ME MIND' in name_upper: return '#9D5C63'
    elif 'MFLOW' in name_upper: return '#E5989B'
    elif 'BE ON CLOUD' in name_upper or 'CHANGE' in name_upper: return '#9C7A65'
    else: return '#8D99AE'

# 5. โหลดไฟล์ข้อมูล
DATA_FILE = 'thaibl_dataset.xlsx'
if not os.path.exists(DATA_FILE):
    st.error(f"ไม่พบไฟล์ `{DATA_FILE}` กรุณาอัปโหลดไฟล์ไว้ในโฟลเดอร์เดียวกับ `app.py`")
    st.stop()

df_yearly, df_studio, df_channel = load_and_clean_data(DATA_FILE)

# คำนวณแบบจำลอง Linear Regression (Forecasting 2027-2028)
valid_reg = df_yearly.dropna(subset=['ปี (ค.ศ.)', 'จำนวนเรื่อง_เฉลี่ย'])
x_all = valid_reg['ปี (ค.ศ.)'].astype(float).values
y_all = valid_reg['จำนวนเรื่อง_เฉลี่ย'].astype(float).values

slope, intercept = np.polyfit(x_all, y_all, 1)
y_pred_fit = slope * x_all + intercept
ss_res = np.sum((y_all - y_pred_fit) ** 2)
ss_tot = np.sum((y_all - np.mean(y_all)) ** 2)
r_squared = 1 - (ss_res / ss_tot) if ss_tot != 0 else 0

pred_2027 = round(slope * 2027 + intercept)
pred_2028 = round(slope * 2028 + intercept)
last_actual = y_all[-1] if len(y_all) > 0 else 1
pct_2027 = ((pred_2027 - last_actual) / last_actual) * 100

df_forecast = pd.DataFrame([
    {'ปี (ค.ศ.)': 2027, 'จำนวนเรื่อง_เฉลี่ย': pred_2027, 'MDL_Score_Avg': np.nan, 'Watchers_Avg': np.nan, 'สถานะข้อมูล': 'พยากรณ์ (Linear Regression)'},
    {'ปี (ค.ศ.)': 2028, 'จำนวนเรื่อง_เฉลี่ย': pred_2028, 'MDL_Score_Avg': np.nan, 'Watchers_Avg': np.nan, 'สถานะข้อมูล': 'พยากรณ์ (Linear Regression)'},
])
df_yearly_full = pd.concat([df_yearly, df_forecast], ignore_index=True)

# 6. Sidebar (ข้อมูลโครงงาน + ตัวกรองข้อมูลเชิงโต้ตอบ)
with st.sidebar:
    st.header("🎛️ ตัวกรองข้อมูลเชิงโต้ตอบ")
    years_list = sorted(df_yearly['ปี (ค.ศ.)'].dropna().astype(int).unique().tolist())
    start_year = st.selectbox("📅 ปีเริ่มต้น (Start Year)", years_list, index=0)
    end_year = st.selectbox("📅 ปีสิ้นสุด (End Year)", years_list, index=len(years_list)-1)

    channel_filter = st.selectbox(
        "📺 ประเภทช่องทางออกอากาศ",
        ["ทั้งหมด (ออนไลน์ & ทีวีดิจิทัล)", "เฉพาะแพลตฟอร์มออนไลน์ (Streaming)", "เฉพาะช่องทีวีดิจิทัล (Digital TV)"]
    )

    top_studio_choice = st.selectbox(
        "🏢 อันดับค่ายผู้ผลิต (Top Studios)",
        ["แสดงทั้งหมด 10 อันดับแรก", "แสดง Top 8 ค่ายผู้ผลิต", "แสดง Top 5 ค่ายผู้ผลิต"]
    )
    top_n = 10 if "10" in top_studio_choice else (8 if "8" in top_studio_choice else 5)

    st.divider()
    st.header("📌 ข้อมูลโครงงาน")
    st.write("**ผู้จัดทำ:** นางสาววรรณนิภา ศักดิ์พรหม")
    st.write("**รหัสนักศึกษา:** 056860405014-2")
    st.write("**สาขาวิชา:** วิศวกรรมคอมพิวเตอร์")
    st.write("**เสนอ:** อาจารย์วีรวรรณ จันทนะทรัพย์")
    st.write("**รายวิชา:** Data Visualization (2/2569)")
    st.markdown("**แหล่งข้อมูล:** [MyDramaList](https://mydramalist.com/list/L60nAgo4) • [Rocket Media Lab](https://rocketmedialab.co/10-years-thai-bl-evolution/)")

# กรองข้อมูลตามที่ผู้ใช้เลือก
if start_year > end_year:
    st.warning("ปีเริ่มต้นมากกว่าปีสิ้นสุด ระบบจะปรับให้เท่ากันอัตโนมัติ")
    start_year = end_year

df_y_filt = df_yearly[(df_yearly['ปี (ค.ศ.)'] >= start_year) & (df_yearly['ปี (ค.ศ.)'] <= end_year)].copy()
df_s_filt = df_studio.sort_values('จำนวนเรื่องสะสม', ascending=False).head(top_n).copy()

if "ออนไลน์" in channel_filter and "ทั้งหมด" not in channel_filter:
    df_c_filt = df_channel[df_channel['ประเภทช่องทาง'] == 'ออนไลน์'].copy()
elif "ทีวีดิจิทัล" in channel_filter and "ทั้งหมด" not in channel_filter:
    df_c_filt = df_channel[df_channel['ประเภทช่องทาง'] == 'ทีวีดิจิทัล'].copy()
else:
    df_c_filt = df_channel.copy()

# 7. ส่วนหัวเว็บ (Header) + ปุ่มดาวน์โหลด CSV
col_head, col_dl = st.columns([4, 1])
with col_head:
    st.title("🎬 The Rise of Thai BL (2016–2028 Analytics)")
    st.markdown("แดชบอร์ดวิเคราะห์การเติบโตของอุตสาหกรรมซีรีส์วายไทย 5 มิติ และแบบจำลองพยากรณ์อนาคต")
with col_dl:
    st.write("")
    csv_data = df_yearly_full.to_csv(index=False).encode('utf-8-sig')
    st.download_button(
        label="📥 ดาวน์โหลดข้อมูล (CSV)",
        data=csv_data,
        file_name="thai_bl_analytics_2016_2028.csv",
        mime="text/csv",
        use_container_width=True
    )

# 8. การ์ด KPI 5 ตัว
total_series = df_y_filt['จำนวนเรื่อง_เฉลี่ย'].sum()
top_studio_row = df_studio.sort_values('จำนวนเรื่องสะสม', ascending=False).iloc[0]
max_mdl = df_y_filt['MDL_Score_Avg'].max()
max_mdl_year = df_y_filt.loc[df_y_filt['MDL_Score_Avg'].idxmax(), 'ปี (ค.ศ.)'] if pd.notna(max_mdl) else '-'

k1, k2, k3, k4, k5 = st.columns(5)
k1.metric("📚 จำนวนซีรีส์รวม", f"{total_series:,.0f} เรื่อง", f"เติบโตเฉลี่ย +{slope:.2f} เรื่อง/ปี")
k2.metric("🏆 ค่ายผู้นำตลาดอันดับ 1", f"{top_studio_row['ค่ายผู้ผลิต']}", f"{int(top_studio_row['จำนวนเรื่องสะสม'])} เรื่องสะสม")
k3.metric("⭐ คะแนนรีวิวเฉลี่ยสูงสุด", f"{max_mdl:.2f} / 10" if pd.notna(max_mdl) else "N/A", f"ปี ค.ศ. {max_mdl_year}")
k4.metric("🔮 ค่าพยากรณ์ปี 2027", f"{pred_2027} เรื่อง", f"{pct_2027:+.1f}% จากปีล่าสุด")
k5.metric("🚀 ค่าพยากรณ์ปี 2028", f"{pred_2028} เรื่อง", f"R² = {r_squared:.4f}")

st.divider()

# 9. แสดงกราฟทั้ง 6 กราฟ
row1_col1, row1_col2 = st.columns(2)

with row1_col1:
    st.subheader("1. การเติบโตของจำนวนซีรีส์ Thai BL รายปี")
    st.caption("เปรียบเทียบปริมาณการผลิตและเส้นแนวโน้มการขยายตัว (มิติที่ 1)")
    fig1, ax1 = plt.subplots(figsize=(7, 4))
    ax1.bar(df_y_filt['ปี (ค.ศ.)'], df_y_filt['จำนวนเรื่อง_เฉลี่ย'], color='#F16D3C', alpha=0.88)
    ax1.plot(df_y_filt['ปี (ค.ศ.)'], df_y_filt['จำนวนเรื่อง_เฉลี่ย'], color='#B83B14', marker='o', linewidth=2)
    for x, y in zip(df_y_filt['ปี (ค.ศ.)'], df_y_filt['จำนวนเรื่อง_เฉลี่ย']):
        if pd.notna(y):
            ax1.text(x, y + 1.2, f'{y:.0f}', ha='center', fontsize=8, fontweight='bold')
    ax1.set_xticks(df_y_filt['ปี (ค.ศ.)'])
    ax1.set_ylabel('จำนวนซีรีส์ (เรื่อง)')
    ax1.grid(axis='y', linestyle='--', alpha=0.4)
    plt.tight_layout()
    st.pyplot(fig1)

with row1_col2:
    st.subheader(f"2. อันดับค่ายผู้ผลิตซีรีส์ Thai BL (Top {top_n})")
    st.caption("จำนวนเรื่องสะสมแยกตามสีอัตลักษณ์ของแต่ละค่าย (มิติที่ 2)")
    df_s_plot = df_s_filt.sort_values('จำนวนเรื่องสะสม', ascending=True)
    colors_s = [get_studio_color(x) for x in df_s_plot['ค่ายผู้ผลิต']]
    fig2, ax2 = plt.subplots(figsize=(7, 4))
    ax2.barh(df_s_plot['ค่ายผู้ผลิต'].astype(str).tolist(), df_s_plot['จำนวนเรื่องสะสม'].astype(float).tolist(), color=colors_s, alpha=0.92)
    for idx, val in enumerate(df_s_plot['จำนวนเรื่องสะสม'].astype(float).tolist()):
        ax2.text(val + 0.6, idx, f'{int(val)} เรื่อง', va='center', fontsize=8, fontweight='bold')
    ax2.set_xlabel('จำนวนเรื่องสะสม')
    ax2.set_xlim(0, df_s_plot['จำนวนเรื่องสะสม'].max() + 10)
    ax2.grid(axis='x', linestyle='--', alpha=0.4)
    plt.tight_layout()
    st.pyplot(fig2)

row2_col1, row2_col2 = st.columns(2)

with row2_col1:
    st.subheader("3. จำนวนซีรีส์แยกตามช่องทาง/แพลตฟอร์ม")
    st.caption("เปรียบเทียบสัดส่วนการออกอากาศระหว่างสตรีมมิ่งและทีวีดิจิทัล (มิติที่ 3)")
    df_c_plot = df_c_filt.dropna(subset=['จำนวนเรื่อง_ตัวเลข']).sort_values('จำนวนเรื่อง_ตัวเลข', ascending=True).tail(10)
    labels_c = df_c_plot['ชื่อช่องทาง_แสดงผล'].astype(str).tolist()
    values_c = df_c_plot['จำนวนเรื่อง_ตัวเลข'].astype(float).tolist()
    colors_c = ['#4A6FA5' if str(t) == 'ออนไลน์' else '#E08E6D' for t in df_c_plot['ประเภทช่องทาง'].tolist()]
    
    fig3, ax3 = plt.subplots(figsize=(7, 4))
    ax3.barh(labels_c, values_c, color=colors_c, alpha=0.9)
    for idx, val in enumerate(values_c):
        ax3.text(val + 0.5, idx, f'{val:.0f}', va='center', fontsize=8, fontweight='bold')
    ax3.set_xlabel('จำนวนเรื่องที่ออกอากาศ')
    ax3.grid(axis='x', linestyle='--', alpha=0.4)
    plt.tight_layout()
    st.pyplot(fig3)

with row2_col2:
    st.subheader("4. แนวโน้มคะแนนรีวิวเฉลี่ยบน MyDramaList")
    st.caption("คะแนนความนิยมและคุณภาพบท/การผลิตเฉลี่ยรายปี (เต็ม 10) (มิติที่ 4)")
    df_p_plot = df_y_filt.dropna(subset=['MDL_Score_Avg'])
    fig4, ax4 = plt.subplots(figsize=(7, 4))
    ax4.plot(df_p_plot['ปี (ค.ศ.)'], df_p_plot['MDL_Score_Avg'], color='#8E7AB5', marker='s', linewidth=2.5)
    ax4.fill_between(df_p_plot['ปี (ค.ศ.)'], df_p_plot['MDL_Score_Avg'], color='#8E7AB5', alpha=0.15)
    for x, y in zip(df_p_plot['ปี (ค.ศ.)'], df_p_plot['MDL_Score_Avg']):
        ax4.text(x, y + 0.05, f'{y:.2f}', ha='center', fontsize=8, fontweight='bold')
    ax4.set_xticks(df_p_plot['ปี (ค.ศ.)'])
    ax4.set_ylabel('คะแนนเฉลี่ย (เต็ม 10)')
    ax4.grid(axis='y', linestyle='--', alpha=0.4)
    plt.tight_layout()
    st.pyplot(fig4)

row3_col1, row3_col2 = st.columns(2)

with row3_col1:
    st.subheader("5. แนวโน้มจำนวนผู้ชมเฉลี่ย (Watchers Avg)")
    st.caption("จำนวนบัญชีผู้ติดตามเฉลี่ยต่อเรื่องบนแพลตฟอร์มฐานข้อมูลสากล (มิติที่ 5)")
    df_v_plot = df_y_filt.dropna(subset=['Watchers_Avg'])
    fig5, ax5 = plt.subplots(figsize=(7, 4))
    ax5.bar(df_v_plot['ปี (ค.ศ.)'], df_v_plot['Watchers_Avg'], color='#6B9080', alpha=0.88)
    for x, y in zip(df_v_plot['ปี (ค.ศ.)'], df_v_plot['Watchers_Avg']):
        ax5.text(x, y + (y * 0.02), f'{y:,.0f}', ha='center', fontsize=7.5, fontweight='bold')
    ax5.set_xticks(df_v_plot['ปี (ค.ศ.)'])
    ax5.set_ylabel('Watchers เฉลี่ย (บัญชี)')
    ax5.grid(axis='y', linestyle='--', alpha=0.4)
    plt.tight_layout()
    st.pyplot(fig5)

with row3_col2:
    st.subheader("6. แบบจำลองพยากรณ์แนวโน้มอนาคต (ปี 2027–2028)")
    st.caption(f"Linear Regression (R² = {r_squared:.4f}) คาดการณ์ {pred_2027} เรื่อง (2027) และ {pred_2028} เรื่อง (2028)")
    fig6, ax6 = plt.subplots(figsize=(7, 4))
    x_line = np.arange(x_all.min(), 2029)
    y_line = slope * x_line + intercept
    ax6.scatter(x_all, y_all, color='#4A6FA5', s=60, label='ข้อมูลจริง', zorder=5)
    ax6.plot(x_line, y_line, color='#B83B14', linestyle='--', linewidth=2, label='เส้นแนวโน้ม (Linear)')
    ax6.scatter([2027, 2028], [pred_2027, pred_2028], color='#F16D3C', s=90, marker='D', label='ค่าพยากรณ์', zorder=6)
    ax6.text(2027, pred_2027 + 2.5, f'{pred_2027}', ha='center', fontsize=9, fontweight='bold', color='#B83B14')
    ax6.text(2028, pred_2028 + 2.5, f'{pred_2028}', ha='center', fontsize=9, fontweight='bold', color='#B83B14')
    ax6.set_xticks(list(range(int(x_all.min()), 2029)))
    ax6.set_ylabel('จำนวนซีรีส์ (เรื่อง)')
    ax6.legend()
    ax6.grid(axis='y', linestyle='--', alpha=0.4)
    plt.tight_layout()
    st.pyplot(fig6)

st.divider()

# 10. ตารางสำรวจข้อมูลเชิงลึก (Data Explorer)
st.subheader("📂 ตารางสำรวจข้อมูลเชิงลึก (Data Explorer)")
tab_y, tab_s, tab_c = st.tabs(["สถิติรายปี & พยากรณ์", "อันดับค่ายผู้ผลิต", "ช่องทางออกอากาศ"])

with tab_y:
    df_y_disp = df_yearly_full.rename(columns={
        'จำนวนเรื่อง_เฉลี่ย': 'จำนวนซีรีส์ (เรื่อง)',
        'MDL_Score_Avg': 'คะแนนรีวิวเฉลี่ย (MDL)',
        'Watchers_Avg': 'จำนวนผู้ชมเฉลี่ย (Watchers)'
    })
    st.dataframe(df_y_disp, use_container_width=True, hide_index=True)

with tab_s:
    df_s_disp = df_s_filt.copy().reset_index(drop=True)
    df_s_disp.insert(0, 'อันดับ', range(1, len(df_s_disp) + 1))
    total_s = df_s_disp['จำนวนเรื่องสะสม'].sum()
    df_s_disp['สัดส่วนในกลุ่ม (%)'] = (df_s_disp['จำนวนเรื่องสะสม'] / total_s * 100).round(2)
    st.dataframe(df_s_disp[['อันดับ', 'ค่ายผู้ผลิต', 'จำนวนเรื่องสะสม', 'สัดส่วนในกลุ่ม (%)']], use_container_width=True, hide_index=True)

with tab_c:
    df_c_disp = df_c_filt.sort_values('จำนวนเรื่อง_ตัวเลข', ascending=False).reset_index(drop=True)
    df_c_disp.insert(0, 'อันดับ', range(1, len(df_c_disp) + 1))
    st.dataframe(
        df_c_disp[['อันดับ', 'ชื่อช่องทาง_แสดงผล', 'ประเภทช่องทาง', 'จำนวนเรื่อง_ตัวเลข']].rename(
            columns={
                'ชื่อช่องทาง_แสดงผล': 'ชื่อแพลตฟอร์ม / ช่อง',
                'จำนวนเรื่อง_ตัวเลข': 'จำนวนเรื่องที่ออกอากาศ'
            }
        ),
        use_container_width=True,
        hide_index=True
    )
