"""Streamlit chat UI.  Run:  streamlit run app.py"""

import os

import streamlit as st
from dotenv import load_dotenv

from rag import Retriever, answer, load_chunks

load_dotenv()
# On Streamlit Community Cloud, keys live in Secrets instead of .env
try:
    for k, v in st.secrets.items():
        os.environ.setdefault(k, str(v))
except Exception:
    pass

st.set_page_config(page_title="PLC Alarm Assistant", page_icon="🛠️")
st.title("🛠️ PLC Alarm Assistant")
st.caption("Ask about a machine alarm. Answers come only from the alarm list and maintenance manual, with sources.")


@st.cache_resource
def get_retriever() -> Retriever:
    return Retriever(load_chunks())


retriever = get_retriever()

if "history" not in st.session_state:
    st.session_state.history = []

for role, text in st.session_state.history:
    st.chat_message(role).markdown(text)

if question := st.chat_input("e.g. A205 keeps coming after E-stop, what should I check?"):
    st.chat_message("user").markdown(question)
    with st.chat_message("assistant"):
        with st.spinner("Searching the manual..."):
            reply, sources = answer(question, retriever)
        st.markdown(reply)
        if sources:
            with st.expander("Retrieved sources"):
                for c in sources:
                    st.markdown(f"**{c.source}**  \n{c.text}")
    st.session_state.history += [("user", question), ("assistant", reply)]
