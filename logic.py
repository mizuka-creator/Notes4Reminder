import json
from pathlib import Path
import time
import streamlit as st

DATA_FILE = Path("app_data.json")


def load_data() -> dict:
    default = {
        "notes": ["Rangkuman Bab 1 Matematika"],
        "reminders": [{"id": 1, "text": "Latihan soal", "minutes": 15, "done": False}],
        "next_rem_id": 2,
        "selected_rem_id": 1,
        "timer_running": False,
        "timer_end_ts": None,
        "timer_remaining": 15 * 60,
    }
    if DATA_FILE.exists():
        try:
            saved = json.loads(DATA_FILE.read_text(encoding="utf-8"))
            default.update(saved)
        except json.JSONDecodeError:
            pass
    return default


def save_data() -> None:
    payload = {
        "notes": st.session_state.notes,
        "reminders": st.session_state.reminders,
        "next_rem_id": st.session_state.next_rem_id,
        "selected_rem_id": st.session_state.selected_rem_id,
        "timer_running": st.session_state.timer_running,
        "timer_end_ts": st.session_state.timer_end_ts,
        "timer_remaining": st.session_state.timer_remaining,
    }
    DATA_FILE.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")


st.set_page_config(page_title="Persist Notes & Timer", page_icon="💾", layout="wide")

if "loaded" not in st.session_state:
    data = load_data()
    for k, v in data.items():
        st.session_state[k] = v
    st.session_state.loaded = True

# Hitung ulang sisa waktu berdasarkan waktu target selesai (aman walau di-refresh)
if st.session_state.timer_running and st.session_state.timer_end_ts is not None:
    sisa = int(round(st.session_state.timer_end_ts - time.time()))
    if sisa <= 0:
        st.session_state.timer_remaining = 0
        st.session_state.timer_running = False
        st.session_state.timer_end_ts = None
        save_data()
    else:
        st.session_state.timer_remaining = sisa

st.title("💾 Catatan & Timer Anti-Hilang Saat Refresh")

col1, col2 = st.columns(2)

with col1:
    st.subheader("📝 Catatan")
    note_txt = st.text_input("Catatan baru", key="persist_note_input")
    if st.button("Tambah Catatan"):
        if note_txt.strip():
            st.session_state.notes.append(note_txt.strip())
            st.session_state.persist_note_input = ""
            save_data()
            st.rerun()

    for i, n in enumerate(st.session_state.notes):
        c_a, c_b = st.columns([0.8, 0.2])
        c_a.write(f"{i + 1}. {n}")
        if c_b.button("🗑️", key=f"del_n_{i}"):
            st.session_state.notes.pop(i)
            save_data()
            st.rerun()

with col2:
    st.subheader("⏳ Timer")
    mnt = st.session_state.timer_remaining // 60
    dtk = st.session_state.timer_remaining % 60
    st.markdown(f"### {mnt:02d}:{dtk:02d}")

    b1, b2, b3 = st.columns(3)
    if b1.button("Start", disabled=st.session_state.timer_running):
        if st.session_state.timer_remaining > 0:
            st.session_state.timer_running = True
            st.session_state.timer_end_ts = time.time() + st.session_state.timer_remaining
            save_data()
            st.rerun()

    if b2.button("Pause", disabled=not st.session_state.timer_running):
        if st.session_state.timer_end_ts is not None:
            st.session_state.timer_remaining = max(
                0, int(round(st.session_state.timer_end_ts - time.time()))
            )
        st.session_state.timer_running = False
        st.session_state.timer_end_ts = None
        save_data()
        st.rerun()

    if b3.button("Reset"):
        st.session_state.timer_running = False
        st.session_state.timer_end_ts = None
        st.session_state.timer_remaining = 15 * 60
        save_data()
        st.rerun()

if st.session_state.timer_running:
    time.sleep(1)
    st.rerun()
