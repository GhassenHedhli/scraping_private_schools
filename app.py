import streamlit as st
import pandas as pd
from io import BytesIO

FILE_PATH = "ecoles_primaires_privees_tunisie.xlsx"

st.set_page_config(
    page_title="Private Primary Schools Tunisia",
    layout="wide"
)

st.title("🏫 Private Primary Schools – Tunisia")
st.caption("Data source: ecoleprimaire.tn")

# Load data
@st.cache_data
def load_data():
    return pd.read_excel(FILE_PATH)

df = load_data()

# -------------------- SIDEBAR FILTERS --------------------
st.sidebar.header("🔍 Filters")

# Governorate filter
governorates = ["All"] + sorted(df["Governorate"].dropna().unique().tolist())
selected_gov = st.sidebar.selectbox("Governorate", governorates)

# Tags / Area filter
all_tags = sorted(
    set(
        tag.strip()
        for tags in df["Tags / Area"].dropna()
        for tag in tags.split(",")
    )
)

selected_tags = st.sidebar.multiselect(
    "Tags / Area",
    all_tags
)

# Search by school name
search_name = st.sidebar.text_input("Search School Name")

# -------------------- FILTER LOGIC --------------------
filtered_df = df.copy()

if selected_gov != "All":
    filtered_df = filtered_df[filtered_df["Governorate"] == selected_gov]

if selected_tags:
    filtered_df = filtered_df[
        filtered_df["Tags / Area"].apply(
            lambda x: any(tag in str(x) for tag in selected_tags)
        )
    ]

if search_name:
    filtered_df = filtered_df[
        filtered_df["School Name"].str.contains(search_name, case=False, na=False)
    ]

# -------------------- MAIN CONTENT --------------------
st.subheader(f"📊 Results ({len(filtered_df)} schools)")

st.dataframe(
    filtered_df,
    use_container_width=True,
    hide_index=True
)

# -------------------- DOWNLOAD --------------------

output = BytesIO()
filtered_df.to_excel(output, index=False, engine="openpyxl")
output.seek(0)

st.download_button(
    label="⬇️ Download filtered data (Excel)",
    data=output,
    file_name="filtered_ecoles_primaires.xlsx",
    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
)