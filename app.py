import streamlit as st
from datetime import datetime
import pandas as pd
from pathlib import Path
from openai import OpenAI

st.set_page_config(page_title="ひなた記録 Ver.1.5", page_icon="☀️", layout="centered")

DATA_DIR = Path("data")
AUDIO_DIR = DATA_DIR / "audio"
DATA_DIR.mkdir(exist_ok=True)
AUDIO_DIR.mkdir(exist_ok=True)
LOG_FILE = DATA_DIR / "record_log.csv"

STAFF_LIST = ["小久保", "大森としえ", "小野七重", "岸田", "その他"]
USER_LIST = ["長田様", "辰江様", "芳美さん", "三上さん", "藤井さん", "岩堀様", "その他"]

for key, value in {
    "staff_name": STAFF_LIST[0],
    "current_start": "",
    "current_end": "",
    "saved_audio_path": "",
    "transcript": "",
    "draft": "",
}.items():
    if key not in st.session_state:
        st.session_state[key] = value

def now_text():
    return datetime.now().strftime("%Y-%m-%d %H:%M")

def safe_filename(text):
    text = text or "blank"
    for mark in ["/", "\\", ":", "*", "?", '"', "<", ">", "|", " "]:
        text = text.replace(mark, "_")
    return text

def save_log(row):
    if LOG_FILE.exists():
        df = pd.read_csv(LOG_FILE)
        df = pd.concat([df, pd.DataFrame([row])], ignore_index=True)
    else:
        df = pd.DataFrame([row])
    df.to_csv(LOG_FILE, index=False, encoding="utf-8-sig")

def get_openai_client():
    api_key = st.secrets.get("OPENAI_API_KEY", "")
    if not api_key:
        return None
    return OpenAI(api_key=api_key)

def transcribe_audio(audio_path):
    client = get_openai_client()
    if client is None:
        raise RuntimeError("OPENAI_API_KEY が設定されていません。Streamlit の Secrets に登録してください。")
    with open(audio_path, "rb") as audio_file:
        result = client.audio.transcriptions.create(
            model="gpt-4o-mini-transcribe",
            file=audio_file,
            language="ja"
        )
    return result.text

st.title("☀️ ひなた記録 Ver.1.5")
st.caption("録音 → 文字起こし → 記録案作成までの試作版です。")

with st.expander("職員の設定", expanded=False):
    selected_staff = st.selectbox(
        "職員名",
        STAFF_LIST,
        index=STAFF_LIST.index(st.session_state.staff_name) if st.session_state.staff_name in STAFF_LIST else 0
    )
    if selected_staff == "その他":
        other_staff = st.text_input("その他の職員名")
        if other_staff:
            st.session_state.staff_name = other_staff
    else:
        st.session_state.staff_name = selected_staff

st.divider()
st.subheader("支援情報")

selected_user = st.selectbox("利用者名", USER_LIST)
if selected_user == "その他":
    user_name = st.text_input("その他の利用者名", placeholder="例：〇〇様")
else:
    user_name = selected_user

service_type = st.selectbox("種別", ["居宅", "同行", "通院介助", "移動支援", "研修", "その他"])

col1, col2 = st.columns(2)
with col1:
    if st.button("▶ 開始", use_container_width=True):
        st.session_state.current_start = now_text()
        st.success(f"開始：{st.session_state.current_start}")
with col2:
    if st.button("■ 終了", use_container_width=True):
        st.session_state.current_end = now_text()
        st.success(f"終了：{st.session_state.current_end}")

st.info(f"担当：{st.session_state.staff_name}　開始：{st.session_state.current_start or '未入力'}　終了：{st.session_state.current_end or '未入力'}")

st.divider()
st.subheader("🎙 録音")
st.caption("録音後、「録音データを保存」→「文字起こし」の順に押してください。")

audio_value = st.audio_input("報告を録音")

if audio_value is not None:
    st.audio(audio_value)
    if st.button("録音データを保存", use_container_width=True):
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"{timestamp}_{safe_filename(st.session_state.staff_name)}_{safe_filename(user_name)}.wav"
        audio_path = AUDIO_DIR / filename
        with open(audio_path, "wb") as f:
            f.write(audio_value.getbuffer())
        st.session_state.saved_audio_path = str(audio_path)
        st.success(f"録音を保存しました：{filename}")

if st.session_state.saved_audio_path:
    st.caption(f"保存済み録音：{st.session_state.saved_audio_path}")
    if st.button("文字起こし", type="primary", use_container_width=True):
        try:
            with st.spinner("文字起こし中です..."):
                st.session_state.transcript = transcribe_audio(st.session_state.saved_audio_path)
            st.success("文字起こしが完了しました")
        except Exception as e:
            st.error(f"文字起こしに失敗しました：{e}")

st.divider()
st.subheader("文字起こし結果 / 報告メモ")

transcript = st.text_area(
    "文字起こし結果",
    value=st.session_state.transcript,
    height=170,
    placeholder="文字起こし結果がここに入ります。必要に応じて修正できます。"
)
st.session_state.transcript = transcript

memo = st.text_area("補足メモ", placeholder="例：交通費260円。体調変化なし。言い間違いの訂正など。", height=100)

col3, col4 = st.columns(2)
with col3:
    if st.button("記録案を作成", type="primary", use_container_width=True):
        body = transcript.strip()
        if memo.strip():
            body += "\n補足：" + memo.strip()
        st.session_state.draft = f"""【支援記録案】
担当：{st.session_state.staff_name}
利用者：{user_name}
種別：{service_type}
開始：{st.session_state.current_start}
終了：{st.session_state.current_end}
録音ファイル：{st.session_state.saved_audio_path}

【報告内容】
{body}

【記録文】
{user_name}の{service_type}を実施。
{body}
"""
with col4:
    if st.button("入力をリセット", use_container_width=True):
        st.session_state.current_start = ""
        st.session_state.current_end = ""
        st.session_state.saved_audio_path = ""
        st.session_state.transcript = ""
        st.session_state.draft = ""
        st.rerun()

if st.session_state.draft:
    st.text_area("記録案", value=st.session_state.draft, height=280)
    if st.button("保存", use_container_width=True):
        save_log({
            "保存日時": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "担当": st.session_state.staff_name,
            "利用者": user_name,
            "種別": service_type,
            "開始": st.session_state.current_start,
            "終了": st.session_state.current_end,
            "録音ファイル": st.session_state.saved_audio_path,
            "文字起こし": transcript,
            "補足メモ": memo,
            "記録案": st.session_state.draft,
        })
        st.success("保存しました")

st.divider()
st.subheader("管理者用：保存済みログ")

if LOG_FILE.exists():
    df = pd.read_csv(LOG_FILE)
    st.dataframe(df.tail(20), use_container_width=True)
    csv = df.to_csv(index=False, encoding="utf-8-sig")
    st.download_button("CSVをダウンロード", data=csv.encode("utf-8-sig"), file_name="hinata_record_log.csv", mime="text/csv", use_container_width=True)
else:
    st.caption("まだ保存された記録はありません。")
