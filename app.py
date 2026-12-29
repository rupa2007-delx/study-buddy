
import streamlit as st
from pathlib import Path
from pypdf import PdfReader
from pptx import Presentation
from pptx.enum.shapes import MSO_SHAPE_TYPE

from brain import ask_ai
from quiz import make_quiz, get_quiz_mode
from robot import robot_html, background_css

st.set_page_config(
    page_title="Study Buddy",
    page_icon="🤖",
    layout="centered"
)

st.markdown(background_css(), unsafe_allow_html=True)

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
                lines.append(
                    " | ".join(cell.text for cell in row.cells)
                )

    return lines

def read_file(path):

    if path.suffix.lower() == ".pdf":

        reader = PdfReader(str(path))

        return "\n".join(
            page.extract_text() or ""
            for page in reader.pages
        )

    elif path.suffix.lower() == ".pptx":

        prs = Presentation(str(path))
        lines = []

        for slide in prs.slides:
            lines.extend(pptx_text(slide.shapes))

        return "\n".join(lines)

    return ""

robot_slot = st.empty()


def show_robot(mood):

    robot_slot.markdown(
        robot_html(mood),
        unsafe_allow_html=True
    )


show_robot("happy")

st.title("🤖 Study Buddy")

st.markdown(
    """
    ### Hello! I'm Chip 👋

    Your friendly AI study companion!

    Upload your coursework, read your notes,
    generate quizzes and chat with me.
    """
)

st.subheader("📂 Upload your coursework")

uploaded = st.file_uploader(
    "Drop your PDFs or PowerPoint files here",
    type=["pdf", "pptx"],
    accept_multiple_files=True
)

if uploaded:

    saved = 0

    for f in uploaded:

        filename = Path(f.name).name
        destination = DATA / filename

        destination.write_bytes(f.getbuffer())

        saved += 1

    st.success(
        f"Successfully saved {saved} file(s)! 🎉"
    )


st.divider()

st.subheader("📚 My coursework")

files = sorted(
    p for p in DATA.iterdir()
    if p.is_file()
    and p.suffix.lower() in [".pdf", ".pptx"]
)


if not files:

    st.info(
        "My backpack is empty. Upload something! 🎒"
    )

else:

    choice = st.selectbox(
        "Select a file to read",
        [p.name for p in files],
        key="read_choice"
    )

    if st.button(
        "📖 Read my coursework",
        use_container_width=True
    ):

        show_robot("think")

        try:

            text = read_file(DATA / choice)

            if text.strip():

                st.success(
                    f"I read {len(text.split())} words! 🤓"
                )

                st.text_area(
                    "Coursework content",
                    text,
                    height=300
                )

            else:

                st.warning(
                    "I couldn't find any text. "
                    "Is this a scanned document? 🖼️"
                )

        except Exception as e:

            st.error(
                f"Unable to read file: {e}"
            )

        finally:

            show_robot("happy")


    st.divider()

    st.subheader("📝 Test your knowledge")

    st.write(
        "Generate questions from your uploaded coursework."
    )

    quiz_choice = st.selectbox(
        "Choose coursework for your quiz",
        [p.name for p in files],
        key="quiz_choice"
    )


    if st.button(
        "🎲 Generate my quiz",
        use_container_width=True
    ):

        show_robot("think")

        with st.spinner(
            "Chip is preparing your questions... 🤔"
        ):

            try:

                text = read_file(DATA / quiz_choice)

                if not text.strip():

                    st.warning(
                        "No readable text found in this document. "
                        "Please upload a document containing text."
                    )

                else:

                    quiz = make_quiz(text)

                    # Save generated quiz
                    st.session_state.quiz = quiz

                    # New quiz identifier
                    st.session_state.quiz_id = (
                        st.session_state.get("quiz_id", 0) + 1
                    )

                    # Reset previous score
                    st.session_state.quiz_score = None

                    # Get generation mode
                    mode = get_quiz_mode()

                    if mode == "Offline":

                        st.info(
                            "🤖 Chip switched to FREE offline quiz mode. "
                            "No API credits were used!"
                        )

                    else:

                        st.success(
                            "🎉 AI quiz generated successfully!"
                        )

            except Exception as e:

                st.error(
                    f"Quiz generation failed: {e}"
                )

            finally:

                show_robot("happy")


    if "quiz" in st.session_state:

        st.divider()

        st.subheader("✏️ Answer your questions")

        qid = st.session_state.quiz_id

        with st.form("quiz_form"):

            picks = []

            for i, q in enumerate(
                st.session_state.quiz
            ):

                picks.append(
                    st.radio(
                        f"{i + 1}. {q['question']}",
                        q["options"],
                        index=None,
                        key=f"q{qid}_{i}"
                    )
                )

            done = st.form_submit_button(
                "✅ Submit my answers",
                use_container_width=True
            )

        if done:

            if any(pick is None for pick in picks):

                st.warning(
                    "Please answer all questions before submitting! 😊"
                )

            else:

                score = 0

                for q, pick in zip(
                    st.session_state.quiz,
                    picks
                ):

                    correct_answer = q["options"][q["answer"]]

                    if pick == correct_answer:
                        score += 1

                st.session_state.quiz_score = score

        if st.session_state.get("quiz_score") is not None:

            score = st.session_state.quiz_score

            total = len(st.session_state.quiz)

            st.divider()

            st.subheader("🏆 Your quiz results")

            st.progress(score / total)

            st.write(
                f"### Your score: {score}/{total}"
            )

            for i, q in enumerate(
                st.session_state.quiz
            ):

                pick = st.session_state.get(
                    f"q{qid}_{i}"
                )

                correct_answer = q["options"][q["answer"]]

                if pick == correct_answer:

                    st.success(
                        f"✅ Correct: {q['question']}"
                    )

                else:

                    st.error(
                        f"❌ Incorrect: {q['question']}"
                    )

                    st.write(
                        f"**Correct answer:** {correct_answer}"
                    )

                st.info(
                    f"💡 Explanation: {q['explanation']}"
                )

            if score == total:

                show_robot("cheer")

                st.balloons()

                st.success(
                    "🎉 Perfect score! Chip is so proud of you!"
                )

            elif score >= total / 2:

                show_robot("happy")

                st.info(
                    "😊 Nice work! Keep practising!"
                )

            else:

                show_robot("sad")

                st.info(
                    "💪 Don't give up! Let's try again together!"
                )

st.divider()

st.subheader("💬 Chat with Chip")

st.write(
    "Ask questions about your studies or anything you want to learn."
)
if "chat_history" not in st.session_state:

    st.session_state.chat_history = []

for message in st.session_state.chat_history:

    with st.chat_message(message["role"]):

        st.markdown(message["content"])

question = st.chat_input(
    "Ask Chip anything..."
)


if question:
    st.session_state.chat_history.append(
        {
            "role": "user",
            "content": question
        }
    )

    with st.chat_message("user"):

        st.markdown(question)

    show_robot("think")

    with st.chat_message("assistant"):

        with st.spinner("Chip is thinking... 🤔"):

            try:

                answer = ask_ai(question)

            except Exception as e:

                answer = (
                    "Sorry! Chip couldn't connect to the AI service. "
                    f"Reason: {e}"
                )

            st.markdown(answer)

    st.session_state.chat_history.append(
        {
            "role": "assistant",
            "content": answer
        }
    )

    show_robot("happy")


st.divider()

st.markdown(
    """
    <div style="
        text-align:center;
        color:#555;
        padding:15px;
    ">

        🤖 Made with ❤️ for students.

        <br><br>

        Keep learning. Keep growing. Keep smiling! 📚

    </div>
    """,
    unsafe_allow_html=True
)
