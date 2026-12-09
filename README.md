from datetime import datetime
import json
from pathlib import Path
import streamlit as st

st.title("🎨Easy and colorfull Notesreminder📝")
judul_catatan = st.text_input("Judul Catatan", placeholder= "Masukkan judul..", key= "input_judul")
if st.button("🗂️Simpan Judul"):
    st.success(f"Judul tersimpan : ✅✅{judul_catatan.strip()}”)
