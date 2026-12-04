import streamlit as st

from ui.home import render_home

st.set_page_config(page_title="Blockchain-R", layout="wide", initial_sidebar_state="auto")
render_home()
