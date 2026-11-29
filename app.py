import streamlit as st
from llm import ask

st.title("Thazhai test")
if st.button("Ask"):
    st.write(ask("Say hello in Tamil"))