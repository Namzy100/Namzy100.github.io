"""IS 445 Final Project Part 3.1 — a public-facing cinema data story."""
import altair as alt
import pandas as pd
import streamlit as st

DATA_URL = "https://cdn.jsdelivr.net/npm/vega-datasets@1/data/movies.json"
DATA_PAGE = "https://vega.github.io/vega-datasets/datasets/movies/"
CODE_URL = "https://github.com/Namzy100/Namzy100.github.io/blob/main/final_project/blockbuster_streamlit/app.py"

GOLD = "#D3A64D"
BLUE = "#648DB2"
INK = "#EEE9DC"

st.set_page_config(page_title="The Blockbuster Formula", page_icon="🎬", layout="wide")
st.markdown(
    """
    <style>
      .stApp {background: #101216; color: #EEE9DC;}
      .block-container {max-width: 1120px; padding-top: 6rem !important; padding-bottom: 5rem;}
      @media (max-width: 768px) {
        .block-container {padding-top: 5rem !important;}
      }
      h1,h2,h3 {letter-spacing: -.025em;}
      h1 {font-size: clamp(2.5rem, 5vw, 4.5rem) !important; line-height:1.09;}
      h2 {padding-top: .3rem;}
      .eyebrow {color:#D3A64D; font-weight:700; letter-spacing:.18em; font-size:.79rem;}
      .deck {font-size:1.28rem; color:#C7C6C0; max-width:830px; line-height:1.55;}
      .rule {height:1px; background:#3D4147; margin:1.5rem 0 2rem;}
      .note {font-size:.9rem; color:#B9BBC2;}
    </style>
    """,
    unsafe_allow_html=True,
)

st.markdown('<div class="eyebrow">A CINEMA DATA STORY  /  IS 445 FINAL PROJECT</div>',
            unsafe_allow_html=True)
st.title("The Blockbuster Formula")
st.markdown('<p class="deck">What really makes a movie great? Is it the money behind it, the story it tells, or the people who love it?</p>',
            unsafe_allow_html=True)
st.markdown("**Written and visualized by Naman Behl** · Individual project")
st.markdown('<div class="rule"></div>', unsafe_allow_html=True)


@st.cache_data(ttl=86400)
def load_movies():
    data = pd.read_json(DATA_URL)
    data.columns = data.columns.str.replace(" ", "_", regex=False)
    data["Title"] = data["Title"].astype(str)
    numeric = [
        "Production_Budget", "Worldwide_Gross", "IMDB_Rating",
        "Rotten_Tomatoes_Rating", "IMDB_Votes"
    ]
    for column in numeric:
        data[column] = pd.to_numeric(data[column], errors="coerce")
    data["Major_Genre"] = data["Major_Genre"].fillna("Not listed")
    data["Source"] = data["Source"].fillna("Not listed")
    data["Budget_M"] = data["Production_Budget"] / 1_000_000
    return data


try:
    movies = load_movies()
except Exception as error:
    st.error("The movie dataset could not be loaded. Please refresh the page.")
    st.exception(error)
    st.stop()

ratings = movies[
    movies["IMDB_Rating"].between(0, 10) &
    movies["Production_Budget"].gt(0)
].copy()
ratings["Budget_Log"] = ratings["Production_Budget"].apply(
    lambda amount: __import__("math").log10(amount)
)
correlation = ratings[["Budget_Log", "IMDB_Rating"]].corr().iloc[0, 1]

st.markdown(
    "Every film asks us to care about something that isn't real. Yet we spend real money "
    "making them, buying tickets, and arguing about which ones deserve to be called great. "
    "For studios, a success might mean a packed theater. For the rest of us, a great movie "
    "could be one we keep thinking about years later. Those definitions don't always agree."
)
st.markdown(
    "To explore that tension, I used a historical sample of movie budgets, box-office receipts, "
    "IMDb ratings and Rotten Tomatoes scores. The dataset includes thousands of films, but "
    "it isn't a complete history of cinema. Ratings are opinions summarized as numbers, "
    "not objective measures of artistic worth."
)

metric1, metric2, metric3 = st.columns(3)
metric1.metric("Movies in dataset", f"{len(movies):,}")
metric2.metric("Movies with budget + IMDb score", f"{len(ratings):,}")
metric3.metric("Budget–rating correlation", f"{correlation:+.2f}",
               help="Correlation between the logarithm of production budget and IMDb rating, not causation.")

st.markdown('<div class="rule"></div>', unsafe_allow_html=True)
st.subheader("01 / Does a bigger budget make a better movie?")
st.write(
    "The first question sounds simple: if a movie costs more to make, do audiences rate it "
    "more highly? Each dot is a film. Moving right means a bigger production budget; moving "
    "up means a higher IMDb rating. The budget axis uses a logarithmic scale so smaller "
    "movies don't disappear beside giant productions."
)

all_genres = sorted(g for g in movies["Major_Genre"].unique() if g != "Not listed")
left, right = st.columns([2, 1])
with left:
    selected_genres = st.multiselect(
        "Genres to include", options=all_genres, default=all_genres,
        help="Start with all genres, then narrow your view."
    )
with right:
    min_votes = st.select_slider(
        "Minimum IMDb vote count",
        options=[0, 100, 1_000, 10_000, 50_000],
        value=1_000,
        format_func=lambda x: f"{x:,} votes"
    )

filtered = ratings[
    ratings["Major_Genre"].isin(selected_genres) &
    ratings["IMDB_Votes"].ge(min_votes)
].copy()

if len(filtered) == 0:
    st.warning("No films match these settings. Try more genres or a lower vote threshold.")
else:
    st.caption(
        f"Showing {len(filtered):,} movies. Drag across the gold/gray dots to choose a group; "
        "the two smaller charts below will update automatically. Double-click the chart to clear."
    )

    brush = alt.selection_interval(name="selected_films", encodings=["x", "y"])

    driver = (
        alt.Chart(filtered)
        .mark_circle(size=57)
        .encode(
            x=alt.X("Budget_M:Q", scale=alt.Scale(type="log"),
                    axis=alt.Axis(format="~g", tickCount=7),
                    title="Production budget (USD millions, log scale)"),
            y=alt.Y("IMDB_Rating:Q", scale=alt.Scale(domain=[0, 10]),
                    title="IMDb rating (out of 10)"),
            color=alt.condition(brush, alt.value(GOLD), alt.value("#788492")),
            opacity=alt.condition(brush, alt.value(.85), alt.value(.20)),
            tooltip=[
                alt.Tooltip("Title:N", title="Film"),
                alt.Tooltip("Major_Genre:N", title="Genre"),
                alt.Tooltip("Budget_M:Q", title="Budget ($M)", format=".2f"),
                alt.Tooltip("IMDB_Rating:Q", title="IMDb", format=".1f")
            ]
        )
        .add_params(brush)
        .properties(width=800, height=375, title="Explore the films — drag to select")
    )

    chosen_genres = (
        alt.Chart(filtered)
        .transform_filter(brush)
        .mark_bar(color=GOLD)
        .encode(
            x=alt.X("count():Q", title="Number of films"),
            y=alt.Y("Major_Genre:N", sort="-x", title="Genre"),
            tooltip=[
                alt.Tooltip("Major_Genre:N", title="Genre"),
                alt.Tooltip("count():Q", title="Films")
            ]
        )
        .properties(width=350, height=270, title="Which genres are in your selection?")
    )

    chosen_critics = (
        alt.Chart(filtered)
        .transform_filter(brush)
        .transform_filter(
            "isValid(datum.Rotten_Tomatoes_Rating) && "
            "datum.Rotten_Tomatoes_Rating >= 0 && datum.Rotten_Tomatoes_Rating <= 100"
        )
        .transform_calculate(Audience_100="datum.IMDB_Rating * 10")
        .mark_circle(color=BLUE, size=47, opacity=.60)
        .encode(
            x=alt.X("Audience_100:Q", scale=alt.Scale(domain=[0, 100]),
                    title="IMDb score (scaled to 100)"),
            y=alt.Y("Rotten_Tomatoes_Rating:Q",
                    scale=alt.Scale(domain=[0, 100]),
                    title="Rotten Tomatoes critic score"),
            tooltip=[
                alt.Tooltip("Title:N", title="Film"),
                alt.Tooltip("IMDB_Rating:Q", title="IMDb", format=".1f"),
                alt.Tooltip("Rotten_Tomatoes_Rating:Q", title="Critics", format=".0f")
            ]
        )
        .properties(width=350, height=270, title="Do critics agree with viewers?")
    )

    dashboard = alt.vconcat(
        driver, alt.hconcat(chosen_genres, chosen_critics, spacing=32),
        spacing=38
    ).configure_view(stroke=None).configure_axis(
        labelFontSize=12, titleFontSize=13, gridOpacity=.17
    ).configure_title(fontSize=17, anchor="start")

    st.altair_chart(dashboard, use_container_width=True, theme=None)

    st.markdown(
        "This is the part of the story you can investigate yourself. Select a cluster of "
        "expensive films with modest ratings, then try a cluster of less expensive, "
        "highly rated films. Watch how the mix of genres and critic opinions changes. "
        "That contrast is more useful than assuming all big-budget movies behave alike."
    )

st.markdown('<div class="rule"></div>', unsafe_allow_html=True)
st.subheader("02 / Does the kind of story matter?")
st.write(
    "Budget is only one part of a movie. Stories can come from books, real events, "
    "original scripts, comics, or even games. Here I compare typical IMDb ratings "
    "for different story sources. A median is the middle rating when all films in "
    "a category are ordered; it is less sensitive to extreme values than an average."
)

story = movies[movies["IMDB_Rating"].between(0, 10)].copy()
story_counts = story.groupby("Source")["IMDB_Rating"].agg(["count", "median"]).reset_index()
story_counts = story_counts[story_counts["count"] >= 25].copy()
story_counts = story_counts.sort_values("median", ascending=False)

source_plot = (
    alt.Chart(story_counts)
    .mark_bar(color=GOLD, cornerRadiusEnd=3)
    .encode(
        x=alt.X("median:Q", scale=alt.Scale(domain=[0, 10]),
                title="Median IMDb rating (out of 10)"),
        y=alt.Y("Source:N", sort="-x", title="Story source"),
        tooltip=[
            alt.Tooltip("Source:N", title="Source"),
            alt.Tooltip("median:Q", title="Median rating", format=".2f"),
            alt.Tooltip("count:Q", title="Number of films")
        ]
    )
    .properties(height=340, title="How audiences rate films from different story sources")
    .configure_view(stroke=None)
    .configure_axis(labelFontSize=12, titleFontSize=13)
)
st.altair_chart(source_plot, use_container_width=True, theme=None)
st.caption("Contextual visualization 1 — created by Naman Behl using the Vega Movies dataset.")
st.write(
    "This comparison cannot tell us that adapting a book or writing an original script "
    "causes a higher rating. It is a snapshot of the films in this dataset, with very "
    "different sample sizes and missing information across categories. Still, it "
    "encourages a question that feels more interesting than asking which genre wins: "
    "what kinds of stories do viewers connect with?"
)

st.markdown('<div class="rule"></div>', unsafe_allow_html=True)
st.subheader("03 / Popular doesn't always mean profitable")
st.write(
    "A movie can be loved without becoming a box-office hit. It can also sell tickets "
    "without winning over critics. For another perspective, the chart below shows "
    "the typical amount of worldwide box-office revenue recorded for each dollar of "
    "production budget across genres. A value of 2 means two dollars in ticket revenue "
    "for each dollar in the recorded production budget — not two dollars of profit."
)

commercial = movies[
    movies["Production_Budget"].gt(0) &
    movies["Worldwide_Gross"].gt(0) &
    movies["Major_Genre"].ne("Not listed")
].copy()
commercial["Gross_Multiple"] = commercial["Worldwide_Gross"] / commercial["Production_Budget"]
genre_stats = commercial.groupby("Major_Genre")["Gross_Multiple"].agg(
    ["count", "median"]
).reset_index()
genre_stats = genre_stats[genre_stats["count"] >= 25].sort_values("median", ascending=False)

gross_plot = (
    alt.Chart(genre_stats)
    .mark_bar(color=BLUE, cornerRadiusEnd=3)
    .encode(
        x=alt.X("median:Q", title="Median worldwide gross / production budget"),
        y=alt.Y("Major_Genre:N", sort="-x", title="Genre"),
        tooltip=[
            alt.Tooltip("Major_Genre:N", title="Genre"),
            alt.Tooltip("median:Q", title="Gross multiple", format=".2f"),
            alt.Tooltip("count:Q", title="Films")
        ]
    )
    .properties(height=365, title="The financial side: how genres compare")
    .configure_view(stroke=None)
    .configure_axis(labelFontSize=12, titleFontSize=13)
)
st.altair_chart(gross_plot, use_container_width=True, theme=None)
st.caption("Contextual visualization 2 — created by Naman Behl using the Vega Movies dataset.")
st.write(
    "The gap between creative impact and commercial performance is why I don't "
    "think one number can settle what makes a movie great. Box-office totals exclude "
    "many costs, including marketing and the portion of ticket revenue kept by theaters. "
    "The ratios also mix movies released in different years without adjusting for "
    "inflation. Think of these as clues about commercial reach, not actual investment returns."
)

st.markdown('<div class="rule"></div>', unsafe_allow_html=True)
st.subheader("So, is there a blockbuster formula?")
st.markdown(
    "Maybe the question isn't whether we can find the single greatest film. "
    "Maybe it's whether audiences, critics and studios even mean the same thing "
    "when they call something a success. You can use the charts above to make "
    "your own comparison — and decide which kind of greatness matters most to you."
)

with st.expander("Methods, sources and important limitations"):
    st.markdown(
        "The **primary dataset** is [Vega Movies](" + DATA_PAGE + "), "
        "loaded from [this JSON file](" + DATA_URL + "). "
        "It contains 3,201 historical movie records and includes missing entries. "
        "It should not be treated as a random or complete sample of all films."
    )
    st.markdown(
        "The two **contextual visualizations are original charts made for this project**, "
        "not copied images. Their code is available in "
        "[the public GitHub app source](" + CODE_URL + "). "
        "Both use the same underlying Vega Movies data as the main chart."
    )
    st.markdown(
        "**How the charts were made:** The scatter plot uses films with positive recorded "
        "budgets and valid IMDb ratings. The genre and critic charts respond to the "
        "selection made on that scatter plot. The story-source and revenue-multiple "
        "charts group movies into categories with at least 25 valid records."
    )
    st.markdown(
        "**How to interpret the numbers:** IMDb ratings summarize user reviews. "
        "Rotten Tomatoes scores summarize critic review positivity; placing the "
        "two on 0–100 axes does not make them the same measure. Worldwide box-office "
        "revenue is not studio profit, and the data are historical, not current."
    )
    st.markdown(
        "**Source rights:** Vega's catalog does not list a specific license for movies.json. "
        "This classroom article links to the source rather than republishing a downloadable "
        "copy of the complete dataset. Attribution does not establish unrestricted "
        "commercial reuse rights."
    )
    st.markdown(
        "For broader context, IMDb also provides [non-commercial datasets]"
        "(https://developer.imdb.com/non-commercial-datasets/). They are not "
        "used in the figures here."
    )

st.caption("© 2026 Naman Behl · IS 445 Final Project · Film data: Vega Movies")
