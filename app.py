import streamlit as st

st.title("🤖 Study Buddy")
st.write("Beep boop! I'm your study robot.")

name = st.text_input("What's your name?")

if name:
    st.success(f"Hi {name}! Ready to study today?")
    st.balloons()