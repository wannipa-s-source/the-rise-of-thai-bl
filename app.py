import streamlit as st
import pandas as pd
import numpy as np
import re
import plotly.express as px
import plotly.graph_objects as go

# ---------------------------------------------------------
# 1. ตั้งค่าหน้าเว็บ (Page Config)
# ---------------------------------------------------------
st.set_page_config(
    page_title="The Rise of Thai BL - Dashboard",
    page_icon="🎬",
    layout="wide"
)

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

    # ทำความสะอาดหัวตารางและลบข้อมูลซ้ำ
    for df in [df_series, df_studio, df_channel, df_pop, df_viewers]:
        df.columns = df.columns.str.replace('\n', '').str.strip()
        df.drop_duplicates(inplace=True)

    # แปลงข้อมูลช่วงตัวเลขเป็นค่าเฉลี่ย
    df_series['จำนวนเรื่อง_เฉลี่ย'] = df_series['จำนวนเรื่อง'].apply(parse_range_to_mean)
    df_studio['จำนวนเรื่องสะสม'] = pd.to_numeric(df_studio['จำนวนเรื่องสะสม'], errors='coerce')
    df_channel['จำนวนเรื่อง_ตัวเลข'] = df_channel['จำนวนเรื่องที่ฉาย (ช่วง 10 ปีแรก)'].apply(parse_range_to_mean)
    df_pop['MDL_Score_Avg'] = df_pop['คะแนนรีวิวเฉลี่ยบน MDL (เต็ม 10)'].apply(parse_range_to_mean)
    df_viewers['Watchers_Avg'] = df_viewers['จำนวน Watchers เฉลี่ย(บัญชี)'].apply(parse_range_to_mean)

    return df_series, df_studio, df_channel, df_pop, df_viewers

# โหลดข้อมูล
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
    if 'GMMTV' in name_upper:
        return '#4A6FA5'  # น้ำเงิน
    elif 'WABI SABI' in name_upper:
        return '#8E7AB5'  # ม่วง
    elif 'COPY A' in name_upper:
        return '#4A4E54'  # ดำ
    elif 'MANDEE' in name_upper or 'DOMUNDI' in name_upper:
        return '#E08E6D'  # ส้มพีช
    elif 'STAR HUNTER' in name_upper:
        return '#D4A3A9'  # ทองอมชมพู
    elif '9NAA' in name_upper:
        return '#E2C068'  # เหลือง
    elif 'TV THUNDER' in name_upper:
        return '#6B9080'  # เขียว
    elif 'ME MIND' in name_upper:
        return '#9D5C63'  # ม่วงอมแดง
    elif 'MFLOW' in name_upper:
        return '#E5989B'  # ชมพู
    elif 'BE ON CLOUD' in name_upper or 'CHANGE' in name_upper:
        return '#9C7A65'  # น้ำตาล
    else:
        return '#8D99AE'  # สีเทา

# ---------------------------------------------------------
# 4. ส่วนหัวของเว็บ (Header & Sidebar)
# ---------------------------------------------------------
st.title("🎬 The Rise of Thai BL: การเติบโตของซีรีส์วายไทย")
st.markdown("**Mini Project 1: Data Visualization and Analytics** | ข้อมูลจาก MyDramaList & RocketMediaLab")

# Sidebar สำหรับกรองข้อมูล
st.sidebar.header("⚙️ ตัวกรองข้อมูล (Filters)")
min_year = int(df_series['ปี (ค.ศ.)'].min())
max_year = int(df_series['ปี (ค.ศ.)'].max())
selected_years = st.sidebar.slider(
    "เลือกช่วงปี (ค.ศ.)",
    min_value=min_year,
    max_value=max_year,
    value=(min_year, max_year)
)

# กรองข้อมูลตามช่วงปีที่เลือก
df_series_filt = df_series[(df_series['ปี (ค.ศ.)'] >= selected_years[0]) & (df_series['ปี (ค.ศ.)'] <= selected_years[1])]
df_viewers_filt = df_viewers[(df_viewers['ปี (ค.ศ.)'] >= selected_years[0]) & (df_viewers['ปี (ค.ศ.)'] <= selected_years[1])]

st.sidebar.markdown("---")
st.sidebar.info(
    "**ผู้จัดทำ:** นางสาววรรณนิภา ศักดิ์พรหม\n\n"
    "**รหัสนักศึกษา:** 056860405014-2\n\n"
    "**รายวิชา:** Data Visualization (2/2569)"
)

# ---------------------------------------------------------
# 5. ตัวเลขสรุปภาพรวม (KPI Metrics)
# ---------------------------------------------------------
col1, col2, col3, col4 = st.columns(4)
with col1:
    total_series = df_series_filt['จำนวนเรื่อง_เฉลี่ย'].sum()
    st.metric("จำนวนซีรีส์รวม (โดยประมาณ)", f"{total_series:,.0f} เรื่อง")
with col2:
    top_studio = df_studio.sort_values('จำนวนเรื่องสะสม', ascending=False).iloc[0]
    st.metric("ค่ายผู้ผลิตอันดับ 1", top_studio['ค่ายผู้ผลิต'], f"{int(top_studio['จำนวนเรื่องสะสม'])} เรื่อง")
with col3:
    avg_watchers = df_viewers_filt['Watchers_Avg'].mean()
    st.metric("Watchers เฉลี่ย/ปี", f"{avg_watchers:,.0f} บัญชี" if pd.notna(avg_watchers) else "N/A")
with col4:
    avg_score = df_pop['MDL_Score_Avg'].mean()
    st.metric("คะแนนรีวิวเฉลี่ยบน MDL", f"{avg_score:.2f} / 10" if pd.notna(avg_score) else "N/A")

st.markdown("---")

# ---------------------------------------------------------
# 6. สร้างแท็บแสดงผลกราฟ (Tabs)
# ---------------------------------------------------------
tab1, tab2, tab3, tab4 = st.tabs([
    "📈 แนวโน้มรายปี & ผู้ชม",
    "🏢 ค่ายผู้ผลิต (Studios)",
    "📺 ช่องทางออกอากาศ (Channels)",
    "🗂️ ข้อมูลดิบ (Dataset)"
])

with tab1:
    st.subheader("1. การเติบโตของจำนวนซีรีส์ Thai BL รายปี")
    fig1 = go.Figure()
    fig1.add_trace(go.Bar(
        x=df_series_filt['ปี (ค.ศ.)'],
        y=df_series_filt['จำนวนเรื่อง_เฉลี่ย'],
        name='จำนวนซีรีส์',
        marker_color='#F16D3C',
        text=df_series_filt['จำนวนเรื่อง_เฉลี่ย'].round(0),
        textposition='outside'
    ))
    fig1.add_trace(go.Scatter(
        x=df_series_filt['ปี (ค.ศ.)'],
        y=df_series_filt['จำนวนเรื่อง_เฉลี่ย'],
        name='เส้นแนวโน้ม',
        mode='lines+markers',
        line=dict(color='#B83B14', width=3)
    ))
    fig1.update_layout(
        xaxis=dict(tickmode='linear'),
        yaxis_title='จำนวนซีรีส์ (เรื่อง)',
        xaxis_title='ปี (ค.ศ.)',
        hovermode='x unified',
        height=450
    )
    st.plotly_chart(fig1, use_container_width=True)

    # กราฟผู้ชม (Viewership)
    st.subheader("2. แนวโน้มจำนวน Watchers เฉลี่ยรายปี (ไม่รวมปีที่ยังเก็บสถิติไม่จบ)")
    df_viewers_plot = df_viewers_filt.dropna(subset=['Watchers_Avg'])
    fig_view = px.line(
        df_viewers_plot,
        x='ปี (ค.ศ.)',
        y='Watchers_Avg',
        markers=True,
        text=df_viewers_plot['Watchers_Avg'].apply(lambda x: f"{x:,.0f}"),
        labels={'Watchers_Avg': 'จำนวน Watchers เฉลี่ย (บัญชี)', 'ปี (ค.ศ.)': 'ปี (ค.ศ.)'}
    )
    fig_view.update_traces(textposition="top center", line=dict(color='#2B4C7E', width=3))
    fig_view.update_layout(xaxis=dict(tickmode='linear'), height=400)
    st.plotly_chart(fig_view, use_container_width=True)

with tab2:
    st.subheader("อันดับค่ายผู้ผลิตซีรีส์ Thai BL (จำนวนเรื่องสะสม)")
    df_studio_sorted = df_studio.sort_values('จำนวนเรื่องสะสม', ascending=True)
    df_studio_sorted['Color'] = df_studio_sorted['ค่ายผู้ผลิต'].apply(get_studio_color)

    fig2 = go.Figure(go.Bar(
        x=df_studio_sorted['จำนวนเรื่องสะสม'],
        y=df_studio_sorted['ค่ายผู้ผลิต'],
        orientation='h',
        marker_color=df_studio_sorted['Color'],
        text=df_studio_sorted['จำนวนเรื่องสะสม'].apply(lambda x: f"{int(x)} เรื่อง"),
        textposition='outside'
    ))
    fig2.update_layout(
        xaxis_title='จำนวนเรื่องสะสม',
        yaxis_title='',
        height=550,
        margin=dict(l=150)
    )
    st.plotly_chart(fig2, use_container_width=True)

with tab3:
    st.subheader("จำนวนซีรีส์ Thai BL แยกตามช่องทาง/แพลตฟอร์ม")
    channel_type = st.radio(
        "เลือกประเภทช่องทาง:",
        ["ทั้งหมด", "ออนไลน์", "ทีวีดิจิทัล"],
        horizontal=True
    )

    df_ch_plot = df_channel.copy()
    if channel_type != "ทั้งหมด":
        df_ch_plot = df_ch_plot[df_ch_plot['ประเภทช่องทาง'].astype(str).str.contains(channel_type)]

    df_ch_sorted = df_ch_plot.sort_values('จำนวนเรื่อง_ตัวเลข', ascending=True)
    colors_ch = ['#C84B59' if 'ออนไลน์' in str(x) else '#2B4C7E' for x in df_ch_sorted['ประเภทช่องทาง']]

    fig3 = go.Figure(go.Bar(
        x=df_ch_sorted['จำนวนเรื่อง_ตัวเลข'],
        y=df_ch_sorted['ชื่อแพลตฟอร์ม / ช่อง'],
        orientation='h',
        marker_color=colors_ch,
        text=df_ch_sorted['จำนวนเรื่อง_ตัวเลข'].apply(lambda x: f"{int(x)}"),
        textposition='outside'
    ))
    fig3.update_layout(
        title='สีแดง = ออนไลน์ (OTT) | สีน้ำเงิน = ทีวีดิจิทัล',
        xaxis_title='จำนวนเรื่องที่ฉาย',
        height=550,
        margin=dict(l=150)
    )
    st.plotly_chart(fig3, use_container_width=True)

with tab4:
    st.subheader("ตรวจสอบข้อมูลดิบหลังทำความสะอาด")
    sheet_choice = st.selectbox(
        "เลือกตารางที่ต้องการดู:",
        ["Series_Count", "Studios", "Channels", "Popularity", "Viewership"]
    )
    if sheet_choice == "Series_Count":
        st.dataframe(df_series, use_container_width=True)
    elif sheet_choice == "Studios":
        st.dataframe(df_studio, use_container_width=True)
    elif sheet_choice == "Channels":
        st.dataframe(df_channel, use_container_width=True)
    elif sheet_choice == "Popularity":
        st.dataframe(df_pop, use_container_width=True)
    elif sheet_choice == "Viewership":
        st.dataframe(df_viewers, use_container_width=True)
