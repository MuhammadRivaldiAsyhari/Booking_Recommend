# streamlit_booking_recommender.py
"""
Streamlit app to display booking recommendations from Airbnb dataset.

How to run:
    streamlit run streamlit_booking_recommender.py

Make sure the CSV file `airbnb_with_kamar_toilet.csv` is in the same directory.
"""

import ast
import re
import pandas as pd
import streamlit as st


@st.cache_data(show_spinner=False)
def load_data(path: str) -> pd.DataFrame:
    """Load Airbnb dataset cached for performance."""
    return pd.read_csv(path)


def main():
    st.set_page_config(page_title="Rekomendasi Booking Airbnb", layout="wide")
    st.title("🛏️ Rekomendasi Booking Airbnb")
    st.caption("Filter dan temukan properti terbaik berdasarkan kebutuhan Anda!")

    # Load the data
    DATA_PATH = "airbnb_cleaned_no_nlp_rating.csv"
    df = load_data(DATA_PATH)

    # Sidebar — filter panel
    st.sidebar.header("🔍 Filter")

    # City filter
    cities = ["All"] + sorted(df["City"].unique().tolist())
    selected_city = st.sidebar.selectbox("Pilih Kota", cities)

    # Bedrooms & bathrooms filters
    min_bedrooms = st.sidebar.number_input("Minimal Kamar", min_value=0, value=1, step=1)
    min_toilets = st.sidebar.number_input("Minimal Toilet", min_value=0, value=1, step=1)


    # Top N results
    top_n = st.sidebar.slider("Tampilkan Top N Hasil", min_value=1, max_value=50, value=10)

    # Apply filters
    filtered_df = df.copy()
    if selected_city != "All":
        filtered_df = filtered_df[filtered_df["City"] == selected_city]

    filtered_df = filtered_df[
        (filtered_df["kamar"] >= min_bedrooms)
        & (filtered_df["toilet"] >= min_toilets)
    ]

    # Sort by rating and limit results
    filtered_df = (
        filtered_df.sort_values("Property ID", ascending=False).head(top_n).reset_index(drop=True)
    )

    # Display summary
    st.subheader(f"Menampilkan {len(filtered_df)} rekomendasi teratas")

    # Create a clickable link column
    def make_clickable(url: str) -> str:
        return f'<a href="{url}" target="_blank">Check Page</a>'

    display_df = filtered_df[
        ["Title", "City", "Area", "kamar", "toilet", "Listing URL"]
    ].copy()
    display_df["Listing URL"] = display_df["Listing URL"].apply(make_clickable)

    # Render table
    st.write(display_df.to_html(escape=False, index=False), unsafe_allow_html=True)

    # Optional: show images
    if st.checkbox("Tampilkan Gambar"):  # pragma: no cover
        for _, row in filtered_df.iterrows():
            st.markdown("---")
            st.subheader(row["Title"])
            # Safely evaluate the list of image URLs
            try:
                imgs = ast.literal_eval(row["Image URLs"]) if isinstance(row["Image URLs"], str) else []
            except (SyntaxError, ValueError):
                imgs = []
            if imgs:
                st.image(imgs[0], use_column_width=True)
            st.markdown(make_clickable(row["Listing URL"]), unsafe_allow_html=True)

    # Download button for filtered data
    @st.cache_data(show_spinner=False)
    def convert_df(dataframe: pd.DataFrame) -> bytes:
        """Convert dataframe to CSV bytes."""
        return dataframe.to_csv(index=False).encode("utf-8")

    csv_bytes = convert_df(filtered_df)
    st.download_button(
        label="📥 Unduh Hasil (CSV)",
        data=csv_bytes,
        file_name="rekomendasi_airbnb.csv",
        mime="text/csv",
    )


if __name__ == "__main__":
    main()
