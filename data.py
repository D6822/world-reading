import gspread, pandas as pd, streamlit as st
import sqlite3
from pathlib import Path


COLS = ["Title", "Author", "Reader", "Country"]

@st.cache_resource

def _ws():
    gc = gspread.service_account_from_dict(dict(st.secrets["gcp_service_account"]))
    return gc.open("Read Around the World").sheet1

def load_books():
        return pd.DataFrame(_ws().get_all_records(), columns=COLS)

def add_book(row):
    _ws().append_row(row)

def save_reader_books(reader, df):
    others = load_books().query("reader != @reader")
    new = pd.concat([others, df.assign(reader=reader)[COLS]], ignore_index=True)
    ws = _ws()
    ws.clear()
    ws.update([COLS] + new.astype(str).values.tolist())