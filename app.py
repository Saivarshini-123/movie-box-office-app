import pandas as pd
import streamlit as st
import matplotlib.pyplot as plt
import seaborn as sns
import ast

# Page Config Setup
st.set_page_config(page_title="TMDB Movie Analytics", layout="wide")
st.title("🎬 TMDB Movie Analytics Dashboard")
st.write("Explore and analyze TMDB movie dataset insights cleanly.")

# Load & Cache Dataset
@st.cache_data
def load_data():
    # File existing datasets integrate handling
    movies_df = pd.read_csv('tmdb_5000_movies.csv')
    credits_df = pd.read_csv('tmdb_5000_credits.csv')

    # Merge on IDs
    merged = movies_df.merge(credits_df, left_on='id', right_on='movie_id', how='inner')

    # Preprocessing null values
    merged['budget'] = pd.to_numeric(merged['budget'], errors='coerce').fillna(0)
    merged['revenue'] = pd.to_numeric(merged['revenue'], errors='coerce').fillna(0)
    merged['vote_average'] = pd.to_numeric(merged['vote_average'], errors='coerce').fillna(0)
    merged['runtime'] = pd.to_numeric(merged['runtime'], errors='coerce').fillna(0)

    return merged

df = load_data()

# Navigation Sidebar
st.sidebar.header("Navigation")
page = st.sidebar.radio("Go to", ["Dashboard", "Movie Search", "Raw Data"])

if page == "Dashboard":
    st.header("📊 Dataset Overview & High-level Metrics")

    # Metric Columns Presentation
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Total Movies", f"{len(df):,}")
    col2.metric("Avg Budget ($)", f"${df['budget'].mean():,.2f}")
    col3.metric("Avg Revenue ($)", f"${df['revenue'].mean():,.2f}")
    col4.metric("Avg Rating", f"{df['vote_average'].mean():.2f} / 10")

    st.markdown("---")

    # Analytics Charts Layout
    chart_col1, chart_col2 = st.columns(2)

    with chart_col1:
        st.subheader("Top 10 High Revenue Movies")
        top_rev = df.sort_values(by='revenue', ascending=False).head(10)
        fig, ax = plt.subplots(figsize=(6, 4))
        sns.barplot(data=top_rev, x='revenue', y='title_x', palette='viridis', ax=ax)
        ax.set_xlabel("Revenue ($)")
        ax.set_ylabel("Movie Title")
        st.pyplot(fig)

    with chart_col2:
        st.subheader("Budget vs Revenue Scatter")
        fig2, ax2 = plt.subplots(figsize=(6, 4))
        sns.scatterplot(data=df[df['budget'] > 0], x='budget', y='revenue', alpha=0.6, color='dodgerblue', ax=ax2)
        ax2.set_xlabel("Budget ($)")
        ax2.set_ylabel("Revenue ($)")
        st.pyplot(fig2)

elif page == "Movie Search":
    st.header("🔍 Movie Detailed Inspection")
    search_query = st.text_input("Enter movie name to search:", "Avatar")

    if search_query:
        matches = df[df['title_x'].str.contains(search_query, case=False, na=False)]

        if not matches.empty:
            movie = matches.iloc[0]
            st.subheader(f"📌 {movie['title_x']}")

            detail_col1, detail_col2 = st.columns(2)
            with detail_col1:
                st.write(f"**Budget:** ${movie['budget']:,}")
                st.write(f"**Revenue:** ${movie['revenue']:,}")
                st.write(f"**Runtime:** {movie['runtime']} mins")
                st.write(f"**Vote Rating:** ⭐ {movie['vote_average']} / 10")
            with detail_col2:
                st.write(f"**Tagline:** {movie['tagline']}")
                st.write(f"**Status:** {movie['status']}")
                st.write(f"**Release Date:** {movie['release_date']}")

            st.write("**Overview:**")
            st.write(movie['overview'])
        else:
            st.error("Requested movie name record in TMDB dataset complete miss down ayindi!")

elif page == "Raw Data":
    st.header("📋 TMDB Processed Dataset Preview")
    st.dataframe(df[['title_x', 'budget', 'revenue', 'popularity', 'vote_average', 'runtime']].head(50))
