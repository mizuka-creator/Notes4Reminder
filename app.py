from datetime import datetime
import json
from pathlib import Path
import streamlit as st

DATA_FILE = Path("notes_data.json")

THEMES = {
    "Coral": {
        "bg_1": "#ff9a9e",
        "bg_2": "#fecfef",
        "accent": "#ff5e7e",
        "surface": "#ffffff",
        "text": "#1f2430",
    },
    "Mint": {
        "bg_1": "#84fab0",
        "bg_2": "#8fd3f4",
        "accent": "#0284c7",
        "surface": "#ffffff",
        "text": "#0f172a",
    },
    "Lavender": {
        "bg_1": "#a18cd1",
        "bg_2": "#fbc2eb",
        "accent": "#7c3aed",
        "surface": "#ffffff",
        "text": "#1e1b4b",
    },
    "Citrus": {
        "bg_1": "#f6d365",
        "bg_2": "#fda085",
        "accent": "#ea580c",
        "surface": "#ffffff",
        "text": "#291d14",
    },
}

CARD_COLORS = {
    "Kuning Cerah": "#fef08a",
    "Pink Pastel": "#fbcfe8",
    "Biru Langit": "#bae6fd",
    "Hijau Mint": "#bbf7d0",
    "Ungu Lembut": "#ddd6fe",
}


def load_notes() -> list[dict]:
    if DATA_FILE.exists():
        try:
            return json.loads(DATA_FILE.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            return []
    return []


def save_notes(notes: list[dict]) -> None:
    DATA_FILE.write_text(
        json.dumps(notes, ensure_ascii=False, indent=2), encoding="utf-8"
    )


st.set_page_config(page_title="ColorNotes & Reminder", page_icon="🌈", layout="centered")

if "notes" not in st.session_state:
    st.session_state.notes = load_notes()

if "theme" not in st.session_state:
    st.session_state.theme = "Coral"

# Sidebar untuk ganti tema & tambah catatan
st.sidebar.header("🎨 Ganti Tema Warna")
selected_theme = st.sidebar.selectbox(
    "Pilih Tema",
    list(THEMES.keys()),
    index=list(THEMES.keys()).index(st.session_state.theme),
)
st.session_state.theme = selected_theme
t = THEMES[selected_theme]

# Terapkan warna tema ke halaman Streamlit
st.markdown(
    f"""
    <style>
        .stApp {{
            background: linear-gradient(135deg, {t["bg_1"]}, {t["bg_2"]});
            color: {t["text"]};
        }}
        .note-box {{
            padding: 16px 18px;
            border-radius: 16px;
            margin-bottom: 12px;
            box-shadow: 0 8px 20px rgba(0, 0, 0, 0.08);
            color: #1f2430;
        }}
        .note-done {{
            opacity: 0.65;
            text-decoration: line-through;
        }}
        .badge-rem {{
            display: inline-block;
            margin-top: 8px;
            padding: 4px 10px;
            border-radius: 999px;
            font-size: 0.82rem;
            font-weight: 700;
            background: rgba(255, 255, 255, 0.8);
        }}
        .badge-due {{
            background: #ef4444;
            color: #ffffff;
        }}
        .stButton > button {{
            background-color: {t["accent"]};
            color: #ffffff;
            border: none;
            border-radius: 10px;
            font-weight: 600;
        }}
    </style>
    """,
    unsafe_allow_html=True,
)

st.title("🌈 ColorNotes & Reminder")
st.caption(f"Tema aktif: **{selected_theme}** — Buat catatan warna-warni dan atur pengingatmu.")

st.sidebar.markdown("---")
st.sidebar.header("➕ Tambah Catatan / Pengingat")
with st.sidebar.form("add_note_form", clear_on_submit=True):
    title = st.text_input("Judul")
    body = st.text_area("Isi Catatan")
    card_color_name = st.selectbox("Warna Kartu", list(CARD_COLORS.keys()))
    use_reminder = st.checkbox("Atur waktu pengingat")
    rem_date = st.date_input("Tanggal Pengingat")
    rem_time = st.time_input("Jam Pengingat")
    submitted = st.form_submit_button("Simpan")

    if submitted:
        if title.strip():
            reminder_iso = ""
            if use_reminder:
                dt = datetime.combine(rem_date, rem_time)
                reminder_iso = dt.isoformat(timespec="minutes")

            st.session_state.notes.insert(
                0,
                {
                    "id": str(datetime.now().timestamp()),
                    "title": title.strip(),
                    "body": body.strip(),
                    "color": CARD_COLORS[card_color_name],
                    "reminder": reminder_iso,
                    "done": False,
                },
            )
            save_notes(st.session_state.notes)
            st.rerun()
        else:
            st.sidebar.warning("Judul catatan wajib diisi.")

filter_mode = st.radio(
    "Tampilkan:",
    ["Semua", "Aktif", "Selesai"],
    horizontal=True,
)

now_iso = datetime.now().isoformat(timespec="minutes")
notes_to_show = [
    n
    for n in st.session_state.notes
    if filter_mode == "Semua"
    or (filter_mode == "Aktif" and not n["done"])
    or (filter_mode == "Selesai" and n["done"])
]

if not notes_to_show:
    st.info("Belum ada catatan. Tambahkan lewat menu di sidebar kiri.")
else:
    for idx, note in enumerate(notes_to_show):
        is_due = bool(note.get("reminder")) and not note["done"] and note["reminder"] <= now_iso
        rem_html = ""
        if note.get("reminder"):
            label = f"⏰ Waktunya! • {note['reminder'].replace('T', ' ')}" if is_due else f"⏰ {note['reminder'].replace('T', ' ')}"
            due_cls = "badge-due" if is_due else ""
            rem_html = f'<div class="badge-rem {due_cls}">{label}</div>'

        done_cls = "note-done" if note["done"] else ""
        body_html = f"<p style='margin:6px 0 0;white-space:pre-line;'>{note['body']}</p>" if note.get("body") else ""

        col_card, col_actions = st.columns([0.78, 0.22])
        with col_card:
            st.markdown(
                f"""
                <div class="note-box" style="background:{note['color']};">
                    <div class="{done_cls}" style="font-size:1.08rem;font-weight:700;">{note['title']}</div>
                    {body_html}
                    {rem_html}
                </div>
                """,
                unsafe_allow_html=True,
            )
        with col_actions:
            btn_label = "Batal" if note["done"] else "Selesai"
            if st.button(btn_label, key=f"done_{note['id']}_{idx}"):
                for item in st.session_state.notes:
                    if item["id"] == note["id"]:
                        item["done"] = not item["done"]
                save_notes(st.session_state.notes)
                st.rerun()

            if st.button("Hapus", key=f"del_{note['id']}_{idx}"):
                st.session_state.notes = [
                    item for item in st.session_state.notes if item["id"] != note["id"]
                ]
                save_notes(st.session_state.notes)
                st.rerun()
