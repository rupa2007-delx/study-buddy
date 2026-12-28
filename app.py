import streamlit as st
from pathlib import Path

DATA = Path("data")
DATA.mkdir(exist_ok=True)

st.title("🤖 Study Buddy")
st.write("Beep boop! Give me your coursework and I'll keep it safe.")

uploaded = st.file_uploader(
    "Drop your PDFs or PPTs here",
    type=["pdf", "pptx"],
    accept_multiple_files=True,
)

if uploaded:
    for f in uploaded:
        (DATA / f.name).write_bytes(f.getbuffer())
    st.success(f"Saved {len(uploaded)} file(s)! 🎉")

st.subheader("📚 My coursework")
files = sorted(DATA.iterdir())

if not files:
    st.info("My backpack is empty. Upload something! 🎒")

for p in files:
    st.write("📄", p.name)