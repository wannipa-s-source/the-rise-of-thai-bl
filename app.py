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
    page_title="The Rise of Thai BL - Data Visualization",
    page_icon="🎬",
    layout="wide"
)

# 2. โหลดฟอนต์ภาษาไทยอัตโนมัติ (ใช้ได้ทั้ง Colab และ Streamlit Cloud)
@st.cache_resource
def setup_thai_font():
    font_path = "Sarabun-Regular.ttf"
    if not os.path.exists(font_path):
        url = "https://github.com/google/fonts/raw/main/ofl/sarabun/Sarabun-Regular.ttf"
        urllib.request.urlretrieve(url, font_path)
    fm.fontManager.addfont(font_path)
    plt.rcParams['font.family'] = 'Sarabun'
    plt.rcParams['font.size'] = 11

setup_thai_font()

# 3. ฟังก์ชันแปลงช่วงตัวเลขให้เป็นค่าเฉลี่ย (Data Transformation)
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

# 4. โหลดและเตรียมข้อมูล (ใช้ @st.cache_data เพื่อไม่ให้โหลดซ้ำทุกครั้งที่กด)
@st.cache_data
def load_and_clean_data(file_path):
    xls = pd.ExcelFile(file_path)
    df_series  = pd.read_excel(xls, sheet_name='Series_Count')
    df_studio  = pd.read_excel(xls, sheet_name='Studios')
    df_channel = pd.read_excel(xls, sheet_name='Channels')
    df_pop     = pd.read_excel(xls, sheet_name='Popularity')
    df_viewers = pd.read_excel(xls, sheet_name='Viewership')

    sheets_dict = {
        'Series_Count': df_series,
        'Studios': df_studio,
        'Channels': df_channel,
        'Popularity': df_pop,
        'Viewership': df_viewers
    }

    for name, df in sheets_dict.items():
        df.columns = df.columns.str.replace('\n', '').str.strip()
        df.drop_duplicates(inplace=True)

    df_series['จำนวนเรื่อง_เฉลี่ย'] = df_series['จำนวนเรื่อง'].apply(parse_range_to_mean)
    df_studio['จำนวนเรื่องสะสม'] = pd.to_numeric(df_studio['จำนวนเรื่องสะสม'], errors='coerce')
    df_channel['จำนวนเรื่อง_ตัวเลข'] = df_channel['จำนวนเรื่องที่ฉาย (ช่วง 10 ปีแรก)'].apply(parse_range_to_mean)
    df_pop['MDL_Score_Avg'] = df_pop['คะแนนรีวิวเฉลี่ยบน MDL (เต็ม 10)'].apply(parse_range_to_mean)
    df_viewers['Watchers_Avg'] = df_viewers['จำนวน Watchers เฉลี่ย(บัญชี)'].apply(parse_range_to_mean)

    return df_series, df_studio, df_channel, df_pop, df_viewers

# 5. ส่วนหัวของเว็บแอป (Header & Sidebar)
st.title("🎬 The Rise of Thai BL (การเติบโตของซีรีส์วายไทย)")
st.markdown("**Mini Project 1: Data Visualization and Analytics**")

with st.sidebar:
    st.header("📌 ข้อมูลโครงงาน")
    st.write("**ผู้จัดทำ:** นางสาววรรณนิภา ศักดิ์พรหม")
    st.write("**รหัสนักศึกษา:** 056860405014-2")
    st.write("**สาขาวิชา:** วิศวกรรมคอมพิวเตอร์")
    st.write("**คณะ:** วิศวกรรมศาสตร์")
    st.write("**เสนอ:** อาจารย์วีรวรรณ จันทนะทรัพย์")
    st.write("**รายวิชา:** Data Visualization (2/2569)")
    st.divider()
    st.write("**แหล่งที่มาของข้อมูล:**")
    st.markdown("- [MyDramaList](https://mydramalist.com/list/L60nAgo4)")
    st.markdown("- [Rocket Media Lab](https://rocketmedialab.co/10-years-thai-bl-evolution/)")

# ตรวจสอบไฟล์ Excel
DATA_FILE = 'thaibl_dataset.xlsx'
if not os.path.exists(DATA_FILE):
    st.error(f"ไม่พบไฟล์ `{DATA_FILE}` กรุณาอัปโหลดไฟล์ไว้ในโฟลเดอร์เดียวกับ `app.py`")
    st.stop()

df_series, df_studio, df_channel, df_pop, df_viewers = load_and_clean_data(DATA_FILE)

# 6. แบ่งแท็บเนื้อหาให้ดูง่าย
tab1, tab2, tab3 = st.tabs(["📊 แดชบอร์ดและกราฟ", "🧹 ข้อมูลหลังทำความสะอาด", "🎯 วัตถุประสงค์และกลุ่มเป้าหมาย"])

with tab1:
    # แผนภูมิที่ 1: การเติบโตของจำนวนซีรีส์ Thai BL รายปี
    st.subheader("1. การเติบโตของจำนวนซีรีส์ Thai BL รายปี (2016–2026)")
    fig1, ax1 = plt.subplots(figsize=(10, 4.5))
    ax1.bar(df_series['ปี (ค.ศ.)'], df_series['จำนวนเรื่อง_เฉลี่ย'], color='#F16D3C', alpha=0.9)
    ax1.plot(df_series['ปี (ค.ศ.)'], df_series['จำนวนเรื่อง_เฉลี่ย'], color='#B83B14', marker='o', linewidth=2.5)
    for x, y in zip(df_series['ปี (ค.ศ.)'], df_series['จำนวนเรื่อง_เฉลี่ย']):
        ax1.text(x, y + 1.5, f'{y:.0f}', ha='center', fontweight='bold')
    ax1.set_title('1. การเติบโตของจำนวนซีรีส์ Thai BL รายปี (2016–2026)', fontsize=14, fontweight='bold')
    ax1.set_xlabel('ปี (ค.ศ.)')
    ax1.set_ylabel('จำนวนซีรีส์ (เรื่อง)')
    ax1.set_xticks(df_series['ปี (ค.ศ.)'])
    ax1.grid(axis='y', linestyle='--', alpha=0.5)
    plt.tight_layout()
    st.pyplot(fig1)

    st.divider()

    # แผนภูมิที่ 2: อันดับค่ายผู้ผลิตซีรีส์ Thai BL
    st.subheader("2. อันดับค่ายผู้ผลิตซีรีส์ Thai BL (จำนวนเรื่องสะสม)")
    df_studio_sorted = df_studio.sort_values('จำนวนเรื่องสะสม', ascending=True)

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

    colors_studio = [get_studio_color(x) for x in df_studio_sorted['ค่ายผู้ผลิต']]

    fig2, ax2 = plt.subplots(figsize=(10, 5.5))
    ax2.barh(df_studio_sorted['ค่ายผู้ผลิต'], df_studio_sorted['จำนวนเรื่องสะสม'], color=colors_studio, alpha=0.92)
    for index, value in enumerate(df_studio_sorted['จำนวนเรื่องสะสม']):
        ax2.text(value + 0.8, index, f'{int(value)} เรื่อง', va='center', fontweight='bold', color='#2B2D42')
    ax2.set_title('2. อันดับค่ายผู้ผลิตซีรีส์ Thai BL (จำนวนเรื่องสะสม)', fontsize=14, fontweight='bold', color='#2B2D42')
    ax2.set_xlabel('จำนวนเรื่องสะสม')
    ax2.set_xlim(0, df_studio_sorted['จำนวนเรื่องสะสม'].max() + 8)
    ax2.grid(axis='x', linestyle='--', alpha=0.4)
    plt.tight_layout()
    st.pyplot(fig2)

with tab2:
    st.subheader("ตัวอย่างข้อมูลหลังการทำความสะอาด (ชีต Viewership)")
    st.dataframe(df_viewers[['ปี (ค.ศ.)', 'จำนวน Watchers เฉลี่ย(บัญชี)', 'Watchers_Avg']], use_container_width=True)

    st.subheader("ดูข้อมูลตารางทั้งหมด")
    sheet_choice = st.selectbox("เลือกชีตที่ต้องการดู", ["Series_Count", "Studios", "Channels", "Popularity", "Viewership"])
    data_map = {
        "Series_Count": df_series,
        "Studios": df_studio,
        "Channels": df_channel,
        "Popularity": df_pop,
        "Viewership": df_viewers
    }
    st.dataframe(data_map[sheet_choice], use_container_width=True)

with tab3:
    st.subheader("วัตถุประสงค์ของโครงงาน")
    st.markdown("""
    1. เพื่อศึกษาแนวโน้มการเติบโตของอุตสาหกรรมซีรีส์ Thai BL ตั้งแต่อดีตจนถึงปัจจุบัน
    2. เพื่อวิเคราะห์ปัจจัยที่ส่งผลต่อความนิยมและคะแนนเรตติ้งของซีรีส์ (เช่น ค่ายผู้ผลิต จำนวนตอน แนวเรื่อง)
    3. เพื่อพัฒนาแบบจำลองพยากรณ์แนวโน้มความสำเร็จของซีรีส์ และนำไปต่อยอดเป็น Interactive Dashboard
    """)
    st.subheader("กลุ่มผู้ใช้งานเป้าหมาย (Target Users)")
    st.markdown("""
    1. **ค่ายผู้ผลิตและผู้กำกับซีรีส์:** ใช้ข้อมูลแนวโน้มตลาดและเรตติ้งเพื่อวางแผนการผลิตคอนเทนต์ให้ตรงใจผู้ชม
    2. **นักการตลาดและสปอนเซอร์:** ใช้ประเมินความคุ้มค่าและเลือกซีรีส์หรือค่ายที่มีศักยภาพในการลงโฆษณา
    3. **แพลตฟอร์มสตรีมมิ่ง:** ใช้เป็นข้อมูลประกอบการตัดสินใจคัดเลือกซีรีส์เข้าสู่แพลตฟอร์ม
    """)
```[cite: 31]

---

### ส่วนที่ 2: วิธีรัน Streamlit ใน Google Colab

1. ตรวจสอบว่าได้อัปโหลดไฟล์ `thaibl_dataset.xlsx` ไว้ในโฟลเดอร์ไฟล์ของ Colab แล้ว
2. เพิ่ม Cell ใหม่ที่ด้านบนหรือด้านล่างสุด แล้วรันคำสั่งสร้างไฟล์ `app.py` (โดยใส่ `%%writefile app.py` ไว้บรรทัดแรกสุดของ Cell ตามด้วยโค้ดในส่วนที่ 1):
   ```python
   %%writefile app.py
   # วางโค้ดจากส่วนที่ 1 ต่อท้ายบรรทัดนี้ได้เลย