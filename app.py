import streamlit as st
from pathlib import Path
from pypdf import PdfReader
from pptx import Presentation
from pptx.enum.shapes import MSO_SHAPE_TYPE
from brain import ask_ai
from quiz import make_quiz
from robot import scene_html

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
robot_slot = st.empty()
robot_slot.markdown(scene_html("happy"), unsafe_allow_html=True)
st.write("Beep boop! I'm Chip. Give me your coursework and I'll keep it safe.")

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

    st.subheader("📝 Quiz me!")
    quiz_choice = st.selectbox("Quiz me on", [p.name for p in files], key="quiz_choice")
    if st.button("🎲 Make a quiz"):
        text = read_file(DATA / quiz_choice)
        if not text.strip():
            st.warning("I couldn't find any text to make questions from. 🖼️")
        else:
            robot_slot.markdown(scene_html("think"), unsafe_allow_html=True)
            with st.spinner("Thinking up questions... 🤔"):
                try:
                    st.session_state.quiz = make_quiz(text)
                    st.session_state.quiz_id = st.session_state.get("quiz_id", 0) + 1
                except Exception as e:
                    st.error(f"Oops, my brain got tangled. 🌀 Reason: {e}")
            robot_slot.markdown(scene_html("happy"), unsafe_allow_html=True)

    if "quiz" in st.session_state:
        qid = st.session_state.quiz_id
        with st.form("quiz_form"):
            picks = []
            for i, q in enumerate(st.session_state.quiz):
                picks.append(
                    st.radio(f"{i + 1}. {q['question']}", q["options"], index=None, key=f"q{qid}_{i}")
                )
            done = st.form_submit_button("✅ Check my answers")

        if done:
            score = 0
            for q, pick in zip(st.session_state.quiz, picks):
                right = q["options"][q["answer"]]
                if pick == right:
                    score += 1
                    st.success(f"✅ {q['question']}")
                else:
                    st.error(f"❌ {q['question']}\n\nAnswer: {right}\n\n{q['explanation']}")
            total = len(st.session_state.quiz)
            if score == total:
                robot_slot.markdown(scene_html("cheer"), unsafe_allow_html=True)
                st.balloons()
                st.write(f"## 🤖🎉 {score}/{total} Perfect! I'm so proud of you!")
            elif score >= total / 2:
                robot_slot.markdown(scene_html("happy"), unsafe_allow_html=True)
                st.write(f"## 🤖😊 {score}/{total} Nice work! Let's get them all next time.")
            else:
                robot_slot.markdown(scene_html("sad"), unsafe_allow_html=True)
                st.write(f"## 🤖💪 {score}/{total} Don't worry, we'll try again together!")

st.subheader("💬 Chat with the robot")
question = st.text_input("Ask me anything")
if st.button("Ask 🤖") and question:
    robot_slot.markdown(scene_html("think"), unsafe_allow_html=True)
    with st.spinner("Thinking..."):
        st.write(ask_ai(question))
    robot_slot.markdown(scene_html("happy"), unsafe_allow_html=True)