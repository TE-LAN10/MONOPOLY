import streamlit as st
import random
from fractions import Fraction

# =====================================
# 頁面設定
# =====================================
st.set_page_config(
    page_title="台北房產統計大亨",
    layout="wide"
)

# =====================================
# 👤 玩家登入
# =====================================
if "player_name" not in st.session_state:
    st.session_state.player_name = ""

if st.session_state.player_name == "":
    st.title("🏠 台北房產統計大亨")
    name = st.text_input("請輸入名字進入遊戲")
    if st.button("進入遊戲"):
        if name.strip() != "":
            st.session_state.player_name = name
            st.rerun()
        else:
            st.warning("請輸入名字！")
    st.stop()

# =====================================
# 1. 核心初始化
# =====================================
def init_game():
    if "wallet" not in st.session_state:
        st.session_state.wallet = 0
    if "stage" not in st.session_state:
        st.session_state.stage = 1
    if "collection" not in st.session_state:
        st.session_state.collection = set()
    if "current_q" not in st.session_state:
        st.session_state.current_q = {}
    if "view" not in st.session_state:
        st.session_state.view = "GAME"
    if "wrong_count" not in st.session_state:
        st.session_state.wrong_count = 0

init_game()

# =====================================
# 2. 房產資料
# =====================================
TAIPEI_DATA = {
    "大安區豪宅": {"price": 3500, "prob": 0.75},
    "信義區商辦": {"price": 1200, "prob": 0.70},
    "中正區學區宅": {"price": 2250, "prob": 0.80},
    "中山區套房": {"price": 1250, "prob": 0.60},
    "松山區店面": {"price": 4000, "prob": 0.65},
    "內湖區科技宅": {"price": 2000, "prob": 0.55},
    "南港區經貿宅": {"price": 1750, "prob": 0.50},
    "士林區景觀宅": {"price": 1800, "prob": 0.45},
    "文山區文教宅": {"price": 1500, "prob": 0.70},
    "萬華區老屋": {"price": 1000, "prob": 0.35}
}

# =====================================
# 3. 成功買房彈窗 (Dialog)
# =====================================
@st.dialog("🎊 簽約成功！")
def show_success_dialog(target, reward):
    st.balloons()
    st.write(f"### 恭喜玩家 {st.session_state.player_name}！")
    st.success(f"你已成功購入：**{target}**")
    st.write(f"這次投資讓你大賺一筆，獲得總報酬：**${reward} 萬**！")
    st.write("這項房產已收錄在你的「房產圖鑑」中。")
    if st.button("繼續致富"):
        st.rerun()

# =====================================
# 4. 輔助邏輯
# =====================================
def apply_penalty():
    st.session_state.wrong_count += 1
    count = st.session_state.wrong_count
    penalty = 200 if count == 1 else (500 if count == 2 else 1000)
    st.session_state.wallet = max(0, st.session_state.wallet - penalty)
    st.error(f"❌ 答錯了！第 {count} 次出錯，扣除 ${penalty} 萬罰金！")

# =====================================
# 5. 側邊欄
# =====================================
st.sidebar.header(f"👤 玩家：{st.session_state.player_name}")
st.sidebar.metric("目前現金", f"${st.session_state.wallet} 萬")

if st.sidebar.button("📜 查看我的房產圖鑑"):
    st.session_state.view = "COLLECTION"
    st.rerun()

if st.sidebar.button("🎮 回去答題"):
    st.session_state.view = "GAME"
    if st.session_state.stage == "MARKET":
        st.session_state.stage = 1
        st.session_state.current_q = {}
    st.rerun()

st.sidebar.markdown("---")
st.sidebar.subheader("⚙️ 管理員選單")
if st.sidebar.button("🚀 直接進入交易所"):
    st.session_state.view = "GAME"
    st.session_state.stage = "MARKET"
    st.rerun()
if st.sidebar.button("🔄 遊戲重置"):
    for key in list(st.session_state.keys()):
        del st.session_state[key]
    st.rerun()

# =====================================
# 6. 房產圖鑑頁面
# =====================================
if st.session_state.view == "COLLECTION":
    st.header("📜 台北房產成就圖鑑")
    cols = st.columns(2)
    for i, name in enumerate(TAIPEI_DATA.keys()):
        with cols[i % 2]:
            if name in st.session_state.collection:
                st.success(f"🏠 已持有：{name}")
            else:
                st.info(f"🔒 未解鎖：{name}")

# =====================================
# 7. 遊戲主流程
# =====================================
elif st.session_state.view == "GAME":

    # --- 第一關 ---
    if st.session_state.stage == 1:
        st.header("第一關：數據中心（集中趨勢與偏態）")
        if "data" not in st.session_state.current_q:
            base = random.randint(80, 150)
            mode_val = base + random.randint(-5, 5)
            extreme = base + random.randint(300, 500)
            data = [base, mode_val, mode_val, base+20, base+30, base+50, extreme]
            random.shuffle(data)
            mean_val = round(sum(data) / len(data), 1)
            median_val = sorted(data)[3]
            skew = "右偏" if mean_val > median_val else "左偏"
            st.session_state.current_q = {"data": data, "mean": mean_val, "median": median_val, "mode": mode_val, "skew": skew}
        
        q = st.session_state.current_q
        st.info(f"成交數據：{q['data']}")
        c1, c2, c3 = st.columns(3)
        user_mean = c1.number_input("平均數（1位小數）", value=0.0, key="mean_input")
        user_median = c2.number_input("中位數", value=0, key="median_input")
        user_mode = c3.number_input("眾數", value=0, key="mode_input")
        user_skew = st.radio("分佈型態", ["左偏", "右偏", "對稱分布"], key="skew_input")

        if st.button("提交分析"):
            if abs(user_mean - q["mean"]) < 0.2 and user_median == q["median"] and user_mode == q["mode"] and user_skew == q["skew"]:
                st.session_state.wallet += 150
                st.session_state.stage = 2
                st.session_state.current_q = {}
                st.session_state.wrong_count = 0
                st.success("🎉 恭喜答對！獲得 $150 萬獎金！")
                st.rerun()
            else:
                apply_penalty()

    # --- 第二關 ---
    elif st.session_state.stage == 2:
        st.header("第二關：簡單機率")
        if "total" not in st.session_state.current_q:
            total = random.choice([12, 16, 20, 24, 30])
            target = random.choice([2, 3, 4, 6])
            st.session_state.current_q = {"total": total, "target": target}
        
        q = st.session_state.current_q
        st.write(f"總共 {q['total']} 個建案，其中有 {q['target']} 個目標物件。")
        answer_str = st.text_input("請問抽中機率是多少？（請輸入最簡分數，如 1/2）", key="fraction_input")
        if st.button("確認機率"):
            try:
                if Fraction(answer_str) == Fraction(q["target"], q["total"]):
                    st.session_state.wallet += 150
                    st.session_state.stage = 3
                    st.session_state.current_q = {}
                    st.session_state.wrong_count = 0
                    st.success("🎉 恭喜答對！獲得 $150 萬獎金！")
                    st.rerun()
                else:
                    apply_penalty()
            except:
                st.error("格式錯誤！請輸入正確的分數格式。")

    # --- 第三關 ---
    elif st.session_state.stage == 3:
        st.header("第三關：期望值")
        if "p_up" not in st.session_state.current_q:
            p_up = random.choice([0.6, 0.7, 0.8])
            st.session_state.current_q = {"p_up": p_up, "p_down": round(1 - p_up, 1), "win": random.randint(500, 800), "loss": random.randint(200, 400)}
        
        q = st.session_state.current_q
        st.write(f"{int(q['p_up'] * 100)}% 機率賺 {q['win']} 萬，{int(q['p_down'] * 100)}% 機率賠 {q['loss']} 萬。")
        user_ev = st.number_input("期望值是多少？", value=0.0, key="ev_input")
        if st.button("提交期望值"):
            correct_ev = round((q["win"] * q["p_up"]) - (q["loss"] * q["p_down"]), 1)
            if abs(user_ev - correct_ev) < 0.1:
                st.session_state.wallet += 150
                st.session_state.stage = 4
                st.session_state.current_q = {}
                st.session_state.wrong_count = 0
                st.success("🎉 恭喜答對！獲得 $150 萬獎金！")
                st.rerun()
            else:
                apply_penalty()

    # --- 第四關 ---
    elif st.session_state.stage == 4:
        st.header("第四關：條件機率")
        if "subsidy_prob" not in st.session_state.current_q:
            subsidy_prob = random.choice([50, 60, 70, 80])
            joint_prob = random.choice([20, 30, 40])
            while joint_prob >= subsidy_prob: joint_prob = random.choice([20, 30, 40])
            st.session_state.current_q = {"subsidy_prob": subsidy_prob, "joint_prob": joint_prob}
        
        q = st.session_state.current_q
        st.write(f"政策補貼機率 {q['subsidy_prob']}%，『房價上漲且有補貼』機率 {q['joint_prob']}%。")
        st.write("已知政府推出補貼，房價上漲的條件機率是多少？")
        user_p = st.slider("請選擇正確答案（%）", 0, 100, 50, key="conditional_prob")
        if st.button("最終判定"):
            correct_p = round((q["joint_prob"] / q["subsidy_prob"]) * 100)
            if user_p == correct_p:
                st.session_state.wallet += 150
                st.session_state.stage = "MARKET"
                st.session_state.current_q = {}
                st.session_state.wrong_count = 0
                st.success("🎉 交易所已開啟！")
                st.rerun()
            else:
                apply_penalty()

    # --- 房地產交易所 ---
    elif st.session_state.stage == "MARKET":
        st.header("🏠 台北房地產交易所")
        target = st.selectbox("選購標的", list(TAIPEI_DATA.keys()))
        info = TAIPEI_DATA[target]
        st.info(f"價格：${info['price']} 萬 ｜ 增值機率：{int(info['prob'] * 100)}%")

        if st.button(f"簽約購買 {target}"):
            if st.session_state.wallet >= info["price"]:
                st.session_state.wallet -= info["price"]
                if random.random() < info["prob"]:
                    reward = int(info["price"] * 1.8)
                    st.session_state.wallet += reward
                    st.session_state.collection.add(target)
                    # 🔥 這裡觸發買房成功彈窗
                    show_success_dialog(target, reward)
                else:
                    st.error(f"😢 投資失敗！【{target}】未能順利增值，損失本金 ${info['price']} 萬！")
            else:
                st.warning("錢不夠，滾回去答題！")