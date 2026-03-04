import streamlit as st
import pandas as pd
import os
from datetime import datetime, timedelta

st.set_page_config(page_title="大港開唱 聽團作戰表", page_icon="🎸", layout="wide")
st.title("🎸 2026 大港開唱 10分鐘戰鬥排表")

# --- 1. 基本設定與資料準備 ---
friends = ["我", "朋友A", "朋友B", "朋友C", "朋友D"]

# 自動產生 12:30 到 21:50，每 10 分鐘一格的時間軸
def generate_time_slots():
    slots = []
    start = datetime.strptime("12:30", "%H:%M")
    end = datetime.strptime("21:50", "%H:%M")
    while start < end:
        next_time = start + timedelta(minutes=10)
        slots.append(f"{start.strftime('%H:%M')} - {next_time.strftime('%H:%M')}")
        start = next_time
    return slots

time_slots = generate_time_slots()

# 從你的圖片擷取出的部分團名 (格式為: 地點 - 團名)
# 這裡先幫你建立清單，你可以根據官方表單把剩下的補齊！
options_0321 = [
    "👀 閒晃 / 休息 / 覓食",
    "南霸天 - 椅子樂團", "南霸天 - The Birthday", "南霸天 - 滅火器", "南霸天 - milet", "南霸天 - 血肉果汁機 ft. 陳亞蘭",
    "海龍王 - NEE", "海龍王 - jOji", "海龍王 - 黑狼/人肉戰車/那卡西", "海龍王 - AVRALIZE", "海龍王 - 無妄合作社", "海龍王 - Käärijä",
    "女神龍 - 海豚刑警", "女神龍 - 漂流出口", "女神龍 - 南瓜妮歌迷俱樂部", "女神龍 - same Sam but different.", "女神龍 - 李竺芯 ft. 妮妮雅", "女神龍 - 謝金燕",
    "海波浪 - 倒車入庫", "海波浪 - DSPS", "海波浪 - Yokkorio", "海波浪 - Mong Tong x XTRUX", "海波浪 - 體熊專科", "海波浪 - 宅邦戰隊"
]

options_0322 = [
    "👀 閒晃 / 休息 / 覓食",
    "南霸天 - 結束バンド", "南霸天 - 芒果醬", "南霸天 - 康士坦的變化球", "南霸天 - 怕胖團", "南霸天 - 拍謝少年", "南霸天 - 落日飛車",
    "海龍王 - EmptyORio", "海龍王 - ゲシュタルト乙女", "海龍王 - 隨性", "海龍王 - NOVELISTS", "海龍王 - 巨大的轟鳴", "海龍王 - Hiromi's Sonicwonder",
    "女神龍 - HUSH", "女神龍 - TOOBOE", "女神龍 - Gummy B x 陳嫺靜", "女神龍 - 當代電影大師", "女神龍 - 鄭宜農", "女神龍 - BAND-MAID", "女神龍 - AiNA THE END"
]

# --- 2. 選擇日期與使用者 ---
col1, col2 = st.columns(2)
with col1:
    selected_friend = st.selectbox("👤 請選擇你是誰：", friends)
with col2:
    day = st.radio("📅 選擇日期：", ["03/21 (六)", "03/22 (日)"], horizontal=True)

# 依據日期設定檔案名稱與下拉選單
FILE_NAME = "megaport_0321_10min.csv" if day == "03/21 (六)" else "megaport_0322_10min.csv"
current_options = options_0321 if day == "03/21 (六)" else options_0322

# 讀取或建立總表
def load_data():
    if os.path.exists(FILE_NAME):
        return pd.read_csv(FILE_NAME, index_col=0)
    else:
        df = pd.DataFrame(index=time_slots, columns=friends)
        df.fillna("👀 閒晃 / 休息 / 覓食", inplace=True)
        return df

master_df = load_data()

st.divider()

# --- 3. 建立個人專屬的檢視與編輯區 ---
st.subheader(f"🤟 {selected_friend} 的專屬時刻表")
st.write("💡 **操作秘訣**：點擊表格內的「我的行程」會出現下拉選單，選好後可以點擊儲存格右下角**往下拖曳**，快速填滿時間！")

# 整理出專屬於目前使用者的 DataFrame
user_df = pd.DataFrame(index=time_slots)
user_df["我的行程"] = master_df[selected_friend]

# 計算每個時段「有哪些朋友跟自己選了一樣的行程」
friends_joining = []
for t in time_slots:
    my_choice = master_df.at[t, selected_friend]
    joining = []
    if my_choice != "👀 閒晃 / 休息 / 覓食":
        for f in friends:
            if f != selected_friend and master_df.at[t, f] == my_choice:
                joining.append(f)
    friends_joining.append("、".join(joining) if joining else "")

user_df["🤝 揪團狀況 (誰也要看)"] = friends_joining

# 使用 Streamlit 的互動式 Data Editor
edited_df = st.data_editor(
    user_df,
    column_config={
        "我的行程": st.column_config.SelectboxColumn(
            "📍 我的行程 (舞台 - 團名)",
            help="選擇你想去看的團",
            width="large",
            options=current_options,
            required=True,
        ),
        "🤝 揪團狀況 (誰也要看)": st.column_config.TextColumn(
            "🤝 揪團狀況 (誰也要看)",
            help="這些朋友跟你選了同一個團！",
            width="medium",
            disabled=True, # 只能看不能改
        )
    },
    use_container_width=True,
    height=600,
)

# --- 4. 儲存機制 ---
if st.button("💾 儲存並更新給朋友看", type="primary"):
    # 將修改後的個人行程寫回總表
    master_df[selected_friend] = edited_df["我的行程"]
    master_df.to_csv(FILE_NAME)
    st.success("✅ 行程已更新！別人現在可以看到你要去哪了。")
    st.rerun() # 重新整理畫面以更新「揪團狀況」

st.divider()

# --- 5. 總表鳥瞰 (可選) ---
with st.expander("👀 點我偷看所有人的完整總表"):
    st.dataframe(master_df, use_container_width=True)