import json, streamlit as st
from data import load_books, save_reader_books
from pathlib import Path

with open(Path(__file__).parents[1] / "countries.geojson") as f:
    countries = sorted(x["properties"]["NAME"] for x in json.load(f)["features"])

books = load_books()
st.subheader("All Books")

books.columns = books.columns.str.strip().str.lower()
readers = st.multiselect("Reader", sorted(books["reader"].dropna().unique()))
view = books[books["reader"].isin(readers)] if readers else books

st.dataframe(view, width="stretch", hide_index=True)
st.download_button("Download CSV", view.to_csv(index=False), "books.csv")

st.divider()
reader = st.session_state.get("reader", "")

if not reader:
    st.info("Enter your name in the sidebar to edit your books.")
else:
    st.subheader(f"Edit {reader}'s books")
    mine = (books[books["reader"] == reader][["title", "author", "country"]]
            .reset_index(drop=True))
    edited = st.data_editor(
        mine, num_rows="dynamic", hide_index=True, key="edit_mine",
        column_config={
            "title": st.column_config.TextColumn("Title", required=True),
            "country": st.column_config.SelectboxColumn(
                "Country", options=countries, required=True),
        },
    )
    if st.button("Save changes"):
        edited = edited.dropna(subset=["title", "country"])
        save_reader_books(reader, edited)
        st.rerun()