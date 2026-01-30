import streamlit as st
import requests

st.title("Aviation Maintenance AI Copilot")

q = st.text_input("Ask a maintenance question")

if q:
    res = requests.post(
        "http://127.0.0.1:8000/ask",
        params={"question": q}
    ).json()

    st.json(res)
