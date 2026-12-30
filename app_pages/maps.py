import streamlit as st
import copy, json, folium
from streamlit_folium import st_folium
from branca.colormap import linear
from data import load_books, add_book
from pathlib import Path

GEO_PATH = Path(__file__).parents[1] / "countries.geojson"


# Load map
@st.cache_data
def load_geo():
    with open(GEO_PATH) as f:
        return json.load(f)

def draw_map(books, key):
    geo = copy.deepcopy(load_geo())
    counts = books["country"].value_counts().to_dict()
    cmap = linear.Reds_09.scale(0, max(counts.values(), default=1))
    cmap.caption = "Books read"

    for f in geo["features"]:
        sub = books[books["country"] == f["properties"]["NAME_LONG"]]
        f["properties"]["total"] = len(sub)
        f["properties"]["readers"] = ", ".join(
            f"{r} ({n})" for r, n in sub["reader"].value_counts().items()) or "-"

    def style(feature):
        n = feature["properties"]["total"]
        return {"fillColor": cmap(n) if n else "#eeeeee",
                "color": "black", "weight": 0.5, "fillOpacity": 0.85}

    # Building base map with folium, adding world map (downloaded from Natural Earth as .geojson)
    m = folium.Map(location=[20, 0], zoom_start=2, tiles=None, min_zoom=2, max_zoom=6)
    m.get_root().html.add_child(folium.Element(
        "<style>.leaflet-container{background:#def3f6;}"
        "path.leaflet-interactive:focus{outline:none;}</style>"))

    folium.GeoJson(geo, style_function=style,
        tooltip=folium.GeoJsonTooltip(fields=["NAME_LONG", "total", "readers"],
                                      aliases=["Country", "Books", "Readers"])).add_to(m)
    
    cmap.add_to(m)

    out = st_folium(m, height=500, width="100%",
                    returned_objects=["last_active_drawing"], key=key)
    feat = out.get("last_active_drawing")
    return feat["properties"]["NAME_LONG"] if feat else None

books = load_books()
reader = st.session_state.get("reader", "")

books.columns = books.columns.str.strip().str.lower()
views = ["Combined"] + sorted(books["reader"].dropna().unique())
view = st.radio("Layer", views, horizontal=True)
shown = books if view == "Combined" else books[books["reader"] == view]

country = draw_map(shown, key=f"map_{view}")

if not reader:
    st.info("Enter your name in the sidebar, then scroll down to add books.")
elif not country:
    st.info("Click a country, then scroll down to add a book.")
else:
    st.subheader(f"Add a book from {country}")
    with st.form("new_book", clear_on_submit=True):
        title = st.text_input("Title")
        author = st.text_input("Author")
        if st.form_submit_button("Submit new entry") and title:
            add_book([title, author, reader, country])
            st.rerun()
    st.write(shown[shown["country"] == country][["title", "author", "reader"]])