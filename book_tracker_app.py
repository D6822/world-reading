import streamlit as st

st.sidebar.title("World Reading Challenge")
st.sidebar.text_input("Your name:", key="reader")

pg = st.navigation([
    st.Page("app_pages/maps.py", title="Map"),
    st.Page("app_pages/data_table.py", title="All Books"),
])
pg.run()