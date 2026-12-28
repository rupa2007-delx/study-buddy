import streamlit as st
from pathlib import Path
from pypdf import PdfReader
from pptx import Presentation
from pptx.enum.shapes import MSO_SHAPE_TYPE
from brain import ask_ai

DATA = Path("data")
DATA.mkdir(exist_ok=True)


def pptx_text(shapes):
    lines = []
    for shape in shapes:
        if shape.shape_type == MSO_SHAPE_TYPE.GROUP:
            lines.extend(pptx_text(shape.shapes))
        elif shape.has_text_frame:
            lines.append(shape.text_frame.text)
        elif shape.has_table:
            for row in shape.table.rows:
                lines.append(" | ".join(cell.text for cell in row.cells))
    return lines


def read_file(path):
    if path.suffix.lower() == ".pdf":
        reader = PdfReader(path)
        return "\n".join((page.extract_text() or "") for page in reader.pages)
    if path.suffix.lower() == ".pptx":
        prs = Presentation(str(path))
        lines = []
        for slide in prs.slides:
            lines.extend(pptx_text(slide.shapes))
        return "\n".join(lines)
    return ""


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
else:
    choice = st.selectbox("Pick a file for me to read", [p.name for p in files])
    if st.button("📖 Read it!"):
        text = read_file(DATA / choice)
        if text.strip():
            st.success(f"I read {len(text.split())} words! 🤓")
            st.text_area("Here's what I found", text, height=300)
        else:
            st.warning("I couldn't find any text. Is it a scanned picture? 🖼️")

st.subheader("💬 Chat with the robot")
question = st.text_input("Ask me anything")
if st.button("Ask 🤖") and question:
    with st.spinner("Thinking..."):
        st.write(ask_ai(question))