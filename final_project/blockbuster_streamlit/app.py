"""IS 445 Final Project Part 3.1 — a public-facing cinema data story."""
import altair as alt
import json
import pandas as pd
import streamlit as st

DATA_URL = "https://cdn.jsdelivr.net/npm/vega-datasets@1/data/movies.json"
DATA_PAGE = "https://vega.github.io/vega-datasets/datasets/movies/"
CODE_URL = "https://github.com/Namzy100/Namzy100.github.io/blob/main/final_project/blockbuster_streamlit/app.py"
TMDB_URL = "https://raw.githubusercontent.com/vamshi121/TMDB-5000-Movie-Dataset/main/tmdb_5000_movies.csv"
TMDB_PAGE = "https://www.kaggle.com/datasets/tmdb/tmdb-movie-metadata"

GOLD = "#D3A64D"
BLUE = "#648DB2"
INK = "#EEE9DC"

st.set_page_config(page_title="The Blockbuster Myth", page_icon="🎬", layout="wide")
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
st.title("The Blockbuster Myth")
st.markdown('<p class="deck">Can a smaller-budget film win at the box office and with audiences?</p>',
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
    data["Gross_Multiple"] = data["Worldwide_Gross"] / data["Production_Budget"].where(data["Production_Budget"].gt(0))
    return data


try:
    movies = load_movies()
except Exception as error:
    st.error("The movie dataset could not be loaded. Please refresh the page.")
    st.exception(error)
    st.stop()

ratings = movies[
    movies["IMDB_Rating"].between(0, 10) &
    movies["Production_Budget"].ge(100_000) &
    movies["Worldwide_Gross"].gt(0)
].copy()
ratings["Budget_Log"] = ratings["Production_Budget"].apply(
    lambda amount: __import__("math").log10(amount)
)
correlation = ratings[["Budget_Log", "IMDB_Rating"]].corr().iloc[0, 1]

st.markdown(
    "A blockbuster usually comes with a blockbuster budget. But some of the movies "
    "we remember most were made with far less money. That made me wonder whether "
    "studios need to spend big to win in two ways: at the box office and with viewers."
)
st.markdown(
    "I started with Vega Movies, a historical collection of budgets, ticket revenue, "
    "IMDb ratings and critic scores. Then I brought in a **second dataset from The "
    "Movie Database (TMDB)** to check the commercial side of the story from another "
    "angle. Neither dataset covers every film, and neither can tell us what makes "
    "art objectively great. But together they let us test a useful assumption: "
    "does bigger spending reliably lead to better outcomes?"
)

metric1, metric2, metric3 = st.columns(3)
metric1.metric("Movies in dataset", f"{len(movies):,}")
metric2.metric("Movies with budget, gross + IMDb", f"{len(ratings):,}")
metric3.metric("Budget–IMDb correlation", f"{correlation:+.2f}",
               help="Correlation between log production budget and IMDb rating in the filtered historical sample; this is not a causal estimate.")

st.markdown('<div class="rule"></div>', unsafe_allow_html=True)
st.subheader("01 / The three-way test: budget, box office and ratings")
st.write(
    "Here is the question at the heart of the project: do movies that cost more "
    "also bring in more ticket revenue and earn better audience ratings? Each dot "
    "is one movie. Its horizontal position shows the production budget, its height "
    "shows worldwide box-office revenue, and its color shows whether it reached "
    "an IMDb rating of at least 7 out of 10. Both money axes use a logarithmic "
    "scale so smaller films can share the picture with major studio releases."
)
st.caption(
    "The dotted reference line marks where reported worldwide gross equals the "
    "production budget. Above it does NOT mean profitable: cinemas, distributors, "
    "marketing and other costs still have to be paid."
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
        f"Showing {len(filtered):,} movies. Drag across the scatter plot to select films; "
        "the genre and critic-rating charts update together. Double-click to reset."
    )

    brush = alt.selection_interval(name="selected_films", encodings=["x", "y"])

    filtered["Worldwide_M"] = filtered["Worldwide_Gross"] / 1_000_000
    filtered["Reception"] = filtered["IMDB_Rating"].apply(
        lambda rating: "IMDb 7+" if rating >= 7 else "Below IMDb 7"
    )

    driver = (
        alt.Chart(filtered)
        .mark_circle(size=70, opacity=.70)
        .encode(
            x=alt.X("Budget_M:Q", scale=alt.Scale(type="log"),
                    axis=alt.Axis(format="~g", tickCount=7),
                    title="Production budget (USD millions, log scale)"),
            y=alt.Y("Worldwide_M:Q", scale=alt.Scale(type="log"),
                    axis=alt.Axis(format="~g", tickCount=7),
                    title="Worldwide box-office revenue (USD millions, log scale)"),
            color=alt.Color(
                "Reception:N",
                scale=alt.Scale(
                    domain=["IMDb 7+", "Below IMDb 7"],
                    range=[GOLD, BLUE]
                ),
                title="Audience reception"
            ),
            opacity=alt.condition(brush, alt.value(.88), alt.value(.16)),
            tooltip=[
                alt.Tooltip("Title:N", title="Film"),
                alt.Tooltip("Major_Genre:N", title="Genre"),
                alt.Tooltip("Budget_M:Q", title="Budget ($M)", format=".2f"),
                alt.Tooltip("Worldwide_M:Q", title="Worldwide gross ($M)", format=".2f"),
                alt.Tooltip("IMDB_Rating:Q", title="IMDb", format=".1f"),
                alt.Tooltip("Gross_Multiple:Q", title="Worldwide gross / budget", format=".2f")
            ]
        )
        .add_params(brush)
        .properties(width=800, height=405,
                    title="Every dot is a film: budget vs. box office, colored by rating")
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

    # One-to-one gross/budget reference, not a profit threshold.
    budget_reference = (
        alt.Chart(pd.DataFrame({
            "Budget_M": [0.1, 1_000],
            "Worldwide_M": [0.1, 1_000]
        }))
        .mark_line(color="#A9ABB0", strokeDash=[5, 5], opacity=.65, size=2)
        .encode(x="Budget_M:Q", y="Worldwide_M:Q")
    )

    dashboard = alt.vconcat(
        alt.layer(budget_reference, driver),
        alt.hconcat(chosen_genres, chosen_critics, spacing=32),
        spacing=38
    ).configure_view(stroke=None).configure_axis(
        labelFontSize=12, titleFontSize=13, gridOpacity=.17
    ).configure_title(fontSize=17, anchor="start")

    st.altair_chart(dashboard, use_container_width=True, theme=None)

    st.markdown(
        "Try brushing a group of low-budget films with strong ticket sales, then "
        "brush a group of large-budget films. The charts below update with the "
        "genres and critic scores of your selection. Hover over the dots to "
        "compare individual films and their gross-to-budget multiples. Gold dots "
        "reached IMDb 7; blue dots did not. Box-office reach and audience love "
        "are related questions, but they are not the same thing."
    )

st.markdown('<div class="rule"></div>', unsafe_allow_html=True)
st.subheader("02 / The smaller-film gamble")
st.write(
    "Now let's look at another collection of movies. The TMDB 5000 dataset records "
    "budgets, worldwide box-office revenue, audience scores and genres for a different "
    "sample of films. I grouped its movies into budget ranges and calculated the "
    "middle (median) amount of worldwide revenue recorded per dollar of production "
    "budget. This matters because a smaller film might generate a bigger multiple "
    "even when its total ticket sales are lower."
)


@st.cache_data(ttl=86400)
def load_tmdb():
    data = pd.read_csv(TMDB_URL)
    for column in ["budget", "revenue", "vote_average", "vote_count"]:
        data[column] = pd.to_numeric(data[column], errors="coerce")
    return data


try:
    tmdb = load_tmdb()
except Exception as error:
    st.error("The second movie dataset couldn't be loaded. Try refreshing.")
    st.exception(error)
    st.stop()

tmdb_financial = tmdb[
    tmdb["budget"].ge(100_000) &
    tmdb["revenue"].gt(0) &
    tmdb["vote_average"].between(0, 10) &
    tmdb["vote_count"].ge(50)
].copy()
tmdb_financial["Gross_Multiple"] = (
    tmdb_financial["revenue"] / tmdb_financial["budget"]
)
tmdb_financial["Budget_Group"] = pd.cut(
    tmdb_financial["budget"],
    bins=[99_999, 1_000_000, 10_000_000, 50_000_000, float("inf")],
    labels=["$0.1M–$1M", "$1M–$10M", "$10M–$50M", "Over $50M"]
)
budget_stats = (
    tmdb_financial.groupby("Budget_Group", observed=True)["Gross_Multiple"]
    .agg(["median", "count"]).reset_index()
)

budget_plot = (
    alt.Chart(budget_stats)
    .mark_bar(color=GOLD, cornerRadiusEnd=3)
    .encode(
        x=alt.X("Budget_Group:N", sort=["$0.1M–$1M", "$1M–$10M", "$10M–$50M", "Over $50M"],
                title="Recorded production budget"),
        y=alt.Y("median:Q", title="Median worldwide revenue / budget"),
        tooltip=[
            alt.Tooltip("Budget_Group:N", title="Budget bracket"),
            alt.Tooltip("median:Q", title="Median gross multiple", format=".2f"),
            alt.Tooltip("count:Q", title="Films")
        ]
    )
    .properties(height=340, title="How does the typical revenue multiple vary by budget?")
    .configure_view(stroke=None)
    .configure_axis(labelFontSize=13, titleFontSize=13)
)
st.altair_chart(budget_plot, use_container_width=True, theme=None)
st.caption(
    "Contextual figure 1 · Original analysis of the separate TMDB 5000 Movies dataset. "
    "Source and code are linked at the end."
)
st.write(
    "These bars aren't a ranking of profit. Revenue is the amount of money reported "
    "from ticket sales, not what a studio takes home after marketing, distribution and "
    "other costs. Films with missing revenue or budgets below $100,000 were left out " 
    "to avoid implausibly tiny budget entries distorting the comparisons. "
    "Still, this is a way to compare commercial outcomes without treating a movie "
    "with a $2 million budget as if it needed the same ticket sales as one costing $200 million."
)

st.markdown('<div class="rule"></div>', unsafe_allow_html=True)
st.subheader("03 / Which genres can balance money and acclaim?")
st.write(
    "One possible explanation is genre. Some kinds of films may attract loyal audiences "
    "without needing huge productions. In the same independent TMDB sample, each point "
    "below represents a genre. The horizontal position shows the median audience score; "
    "the vertical position shows the median worldwide revenue-to-budget multiple. "
    "A point near the upper right combines stronger typical ratings with a higher "
    "commercial multiple, but it still doesn't demonstrate causation."
)

# Movies can have more than one genre in TMDB; one film can count in several groups.
def read_genres(value):
    if not isinstance(value, str):
        return []
    try:
        return [genre["name"] for genre in json.loads(value)]
    except (ValueError, TypeError, KeyError):
        return []

tmdb_financial["Genre"] = tmdb_financial["genres"].apply(read_genres)
genre_rows = tmdb_financial.explode("Genre").dropna(subset=["Genre"])
genre_stats = (
    genre_rows.groupby("Genre")
    .agg(
        count=("id", "size"),
        median_rating=("vote_average", "median"),
        median_multiple=("Gross_Multiple", "median")
    )
    .reset_index()
)
genre_stats = genre_stats[genre_stats["count"] >= 40].copy()

genre_plot = (
    alt.Chart(genre_stats)
    .mark_circle(color=BLUE, opacity=.82)
    .encode(
        x=alt.X("median_rating:Q", scale=alt.Scale(zero=False),
                title="Median TMDB audience score (out of 10)"),
        y=alt.Y("median_multiple:Q",
                title="Median worldwide revenue / budget"),
        size=alt.Size("count:Q", legend=None, scale=alt.Scale(range=[120, 1000])),
        tooltip=[
            alt.Tooltip("Genre:N", title="Genre"),
            alt.Tooltip("median_rating:Q", title="Median rating", format=".2f"),
            alt.Tooltip("median_multiple:Q", title="Median gross multiple", format=".2f"),
            alt.Tooltip("count:Q", title="Films")
        ]
    )
    .properties(height=380, title="Genres: audience reception versus commercial reach")
)
genre_labels = (
    alt.Chart(genre_stats)
    .mark_text(align="left", dx=9, fontSize=12, color=INK)
    .encode(
        x="median_rating:Q",
        y="median_multiple:Q",
        text="Genre:N"
    )
)
st.altair_chart(
    (genre_plot + genre_labels).configure_view(stroke=None).configure_axis(
        labelFontSize=12, titleFontSize=13, gridOpacity=.18
    ),
    use_container_width=True, theme=None
)
st.caption(
    "Contextual figure 2 · Original analysis of TMDB 5000 Movies. "
    "Films with multiple genres appear in more than one genre group."
)
st.write(
    "The genre view complicates the idea of a single blockbuster formula. A median "
    "describes the middle film in a group, not every film, and categories with "
    "different mixes of productions aren't directly comparable in every respect. "
    "TMDB's audience scores also come from a different voting system than IMDb, "
    "so I don't treat a TMDB 7 as equivalent to an IMDb 7."
)

st.markdown('<div class="rule"></div>', unsafe_allow_html=True)
st.subheader("The verdict / A bigger budget isn't a guarantee")
st.markdown(
    "The original movie sample challenges the idea that spending more automatically "
    "brings better audience ratings. The separate TMDB sample adds another layer: "
    "budget brackets and genres can have very different box-office multiples. "
    "Taken together, the charts point to a more interesting question than "
    "'How much should a movie cost?': **what kind of audience is it trying to reach, "
    "and what would success look like at that scale?**"
)
st.markdown(
    "I don't think we can define a great film using one formula. But we can see why "
    "a smaller film may be a worthwhile creative and commercial bet without pretending "
    "that a high revenue multiple guarantees actual profit, or that ratings capture "
    "everything people love about cinema."
)

with st.expander("Data sources, analysis code and important limitations"):
    st.markdown(
        "**Primary dataset:** [Vega Movies](" + DATA_PAGE + "), "
        "loaded from [the source JSON](" + DATA_URL + "). "
        "This is a historical teaching dataset of 3,201 movies, not a comprehensive "
        "or representative census. The first interactive figure uses this dataset."
    )
    st.markdown(
        "**Additional contextual dataset:** [TMDB 5000 Movie Dataset](" + TMDB_PAGE + "), "
        "sourced from The Movie Database and loaded from "
        "[a public GitHub copy](" + TMDB_URL + "). "
        "It contains a different historical sample with budgets, ticket revenue, "
        "vote scores and genres. Both contextual figures (02 and 03) use this "
        "second dataset, not the Vega Movies sample."
    )
    st.markdown(
        "**Original figures and reproducibility:** All three sections were visualized "
        "and coded by Naman Behl. The full implementation and data transformations "
        "for both contextual figures appear in "
        "[the public GitHub source](" + CODE_URL + ")."
    )
    st.markdown(
        "**Methods:** The main chart shows films with recorded budgets of at least "
        "$100,000, positive worldwide revenue, and IMDb scores between 0 and 10, "
        "with optional genre and vote-count filters. Its dot color distinguishes "
        "IMDb ratings of 7+ from lower scores. The independent TMDB figures also "
        "require at least $100,000 in budget, positive reported revenue and "
        "at least 50 rating votes. Budget-group results use medians; genre points "
        "require at least 40 qualifying movies. Films may belong to multiple genres."
    )
    st.markdown(
        "**Important:** Because the two datasets cover different historical film "
        "samples, the supporting figures are a comparison, not a direct "
        "movie-by-movie validation. The $100,000 threshold is a cleaning choice "
        "rather than an industry definition of a small-budget film."
    )
    st.markdown(
        "**Limitations:** Worldwide gross divided by production budget is **not profit** "
        "or return on investment. Marketing expenses, theater revenue shares, and many "
        "other costs are missing. Dollar values are historical, not inflation-adjusted. "
        "IMDb and TMDB ratings come from different audiences and methods. "
        "Missing data and selection biases affect both datasets."
    )
    st.markdown(
        "**Rights and attribution:** The Vega catalog does not specify a license "
        "for this individual teaching file. TMDB credits are acknowledged; "
        "[TMDB describes noncommercial use with attribution]"
        "(https://developer.themoviedb.org/docs/faq). "
        "This classroom article loads the sources without redistributing the "
        "full dataset files or claiming commercial reuse permission."
    )

st.caption("© 2026 Naman Behl · IS 445 Final Project · Film data: Vega Movies and TMDB")
