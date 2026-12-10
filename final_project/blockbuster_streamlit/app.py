"""IS 445 Final Project Part 3.4 — an evidence-led cinema data story."""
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
      .block-container {max-width: 1120px; padding-top: 8.5rem !important; padding-bottom: 5rem;}
      @media (max-width: 768px) {
        .block-container {padding-top: 6.5rem !important;}
      }
      h1,h2,h3 {letter-spacing: -.025em;}
      h1 {font-size: clamp(2.5rem, 5vw, 4.5rem) !important; line-height:1.09;}
      h2 {padding-top: .3rem;}
      .eyebrow {color:#D3A64D; font-weight:700; letter-spacing:.18em; font-size:.79rem;}
      .deck {font-size:1.28rem; color:#C7C6C0; max-width:830px; line-height:1.55;}
      .rule {height:1px; background:#3D4147; margin:1.5rem 0 2rem;}
      .note {font-size:.9rem; color:#B9BBC2;}
      .chapter {font-size:.78rem; letter-spacing:.13em; color:#D3A64D; font-weight:750; margin-top:1rem;}
      div[data-testid="stMetric"] {border-top:1px solid #3F4147; padding-top:14px;}
      .stAlert {border-radius:10px;}
    </style>
    """,
    unsafe_allow_html=True,
)

st.markdown('<div class="eyebrow">A CINEMA DATA STORY  /  IS 445 FINAL PROJECT</div>',
            unsafe_allow_html=True)
st.title("The Blockbuster Myth")
st.markdown('<p class="deck">A bigger budget can buy spectacle. Can it buy an audience—or a hit?</p>',
            unsafe_allow_html=True)
st.markdown("**Written and visualized by Naman Behl** · Individual project")
st.caption("TWO DATA SOURCES · THREE CHAPTERS · ORIGINAL INTERACTIVE VISUALIZATIONS")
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
metric1.metric("Films in Vega Movies", f"{len(movies):,}")
metric2.metric("Movies with budget, gross + IMDb", f"{len(ratings):,}")
metric3.metric("Budget vs. IMDb association", f"{correlation:+.2f}",
               help="Pearson correlation between log budget and IMDb rating, using eligible historical films. Association is not causation.")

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
    chosen_genre = st.selectbox(
        "Explore a genre", options=["All genres"] + all_genres, index=0,
        help="See the whole dataset, or focus on one genre."
    )
with right:
    min_votes = st.select_slider(
        "Minimum IMDb vote count",
        options=[0, 100, 1_000, 10_000, 50_000],
        value=1_000,
        format_func=lambda x: f"{x:,} votes"
    )

filtered = ratings[
    (ratings["Major_Genre"].eq(chosen_genre) if chosen_genre != "All genres"
     else ratings["Major_Genre"].isin(all_genres)) &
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
        .mark_circle(size=70)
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

    # The line is a reference for revenue, NOT a break-even line.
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
    st.caption("Main interactive figure · Original by Naman Behl using Vega Movies.")
    st.markdown("**Source:** [Vega Movies](" + DATA_PAGE + ") · "
                "[JSON used](" + DATA_URL + ") · [Original chart code](" + CODE_URL + ")")

    st.markdown(
        "Try brushing a group of low-budget films with strong ticket sales, then "
        "brush a group of large-budget films. The charts below update with the "
        "genres and critic scores of your selection. Hover over the dots to "
        "compare individual films and their gross-to-budget multiples. Gold dots "
        "reached IMDb 7; blue dots did not. Box-office reach and audience love "
        "are related questions, but they are not the same thing."
    )


st.markdown('<div class="chapter">A FEW FILMS BEHIND THE DOTS</div>', unsafe_allow_html=True)
st.write(
    "The scatter plot is made up of individual titles, not just averages. "
    "Here are examples that meet a simple test: IMDb 7 or above and "
    "worldwide gross at least five times budget, with production budgets "
    "between $500,000 and $10 million. This is a deliberately selective "
    "illustration, not a ranking of cinema or profit."
)
examples = ratings[
    ratings["Production_Budget"].between(500_000, 10_000_000) &
    ratings["Gross_Multiple"].ge(5) &
    ratings["IMDB_Rating"].ge(7) &
    ratings["IMDB_Votes"].ge(1_000)
].copy()
examples = examples.sort_values(
    ["Gross_Multiple", "IMDB_Votes"], ascending=[False, False]
).drop_duplicates("Title").head(3)
if len(examples):
    showcase = st.columns(len(examples))
    for panel, (_, film) in zip(showcase, examples.iterrows()):
        with panel:
            st.markdown(f"**{film['Title']}**")
            st.metric("Worldwide gross / budget", f"{film['Gross_Multiple']:.1f}×")
            st.caption(
                f"Budget ${film['Budget_M']:.2f}M · "
                f"IMDb {film['IMDB_Rating']:.1f}/10 · "
                f"Worldwide gross ${film['Worldwide_Gross'] / 1_000_000:.1f}M"
            )
st.caption(
    "Examples from Vega Movies, ordered by gross-to-budget multiple. "
    "They're illustrative, not evidence of profitability."
)

st.markdown('<div class="rule"></div>', unsafe_allow_html=True)
st.markdown('<div class="chapter">CHAPTER TWO / AN INDEPENDENT CHECK</div>', unsafe_allow_html=True)
st.subheader("What happens when the budget is smaller?")
st.write(
    "The first chart shows individual films, but one collection isn't enough to "
    "settle a question about the movie industry. So I turned to a second source: "
    "the TMDB 5000 Movies dataset. It covers a different historical sample and "
    "includes budgets, worldwide revenue, audience ratings and genres. "
    "I haven't merged the ratings across sources: IMDb and TMDB have different voters. "
    "Instead, the TMDB charts are an independent check on the *pattern*, not a "
    "movie-by-movie confirmation."
)

@st.cache_data(ttl=86400)
def load_tmdb():
    data = pd.read_csv(TMDB_URL)
    for column in ["budget", "revenue", "vote_average", "vote_count"]:
        data[column] = pd.to_numeric(data[column], errors="coerce")
    return data

try:
    tmdb = load_tmdb()
except Exception:
    st.error("The independent TMDB dataset is unavailable right now. Please refresh.")
    st.stop()

tmdb_financial = tmdb[
    tmdb["budget"].ge(100_000) &
    tmdb["revenue"].gt(0) &
    tmdb["vote_average"].between(0, 10) &
    tmdb["vote_count"].ge(50)
].copy()
tmdb_financial["Gross_Multiple"] = tmdb_financial["revenue"] / tmdb_financial["budget"]
tmdb_financial["Budget_Tier"] = pd.cut(
    tmdb_financial["budget"],
    bins=[99_999, 1_000_000, 10_000_000, 50_000_000, float("inf")],
    labels=["$0.1–1M", "$1–10M", "$10–50M", "Over $50M"]
)
tier_order = ["$0.1–1M", "$1–10M", "$10–50M", "Over $50M"]
tier_stats = (
    tmdb_financial.groupby("Budget_Tier", observed=True)
    .agg(median_gross_multiple=("Gross_Multiple", "median"),
         films=("id", "size"))
    .reset_index()
)
st.write(
    "Think about two films: one made for $2 million, another for $200 million. "
    "A $20 million worldwide gross is ten times the first movie's budget, "
    "but only one-tenth of the second movie's. That is why this next figure "
    "compares **gross relative to production budget**, not ticket sales alone. "
    "The bars show the median—the middle film in each budget bracket—rather "
    "than letting a handful of huge hits decide the result."
)
tier_plot = (
    alt.Chart(tier_stats)
    .mark_bar(color=GOLD, cornerRadiusEnd=4)
    .encode(
        x=alt.X("Budget_Tier:N", sort=tier_order, title="Production budget bracket",
                axis=alt.Axis(labelAngle=0)),
        y=alt.Y("median_gross_multiple:Q", title="Median worldwide gross ÷ budget"),
        tooltip=[
            alt.Tooltip("Budget_Tier:N", title="Budget range"),
            alt.Tooltip("median_gross_multiple:Q", title="Median gross multiple", format=".2f"),
            alt.Tooltip("films:Q", title="Films in sample")
        ]
    ).properties(height=330, title="How far does each production dollar go?")
    .configure_view(stroke=None)
    .configure_axis(labelFontSize=13, titleFontSize=13, gridOpacity=.13)
)
st.altair_chart(tier_plot, use_container_width=True, theme=None)
st.caption(
    "ORIGINAL CONTEXTUAL FIGURE 1 · TMDB 5000 Movies · Naman Behl. "
    "The four budget groups have different sample sizes; counts appear below and on hover."
)
st.caption("Films in each bracket: " + " · ".join(
    f"{row.Budget_Tier}: {row.films:,}" for row in tier_stats.itertuples()
))
st.markdown("**Source:** [TMDB 5000 dataset](" + TMDB_PAGE + ") · "
            "[CSV used](" + TMDB_URL + ") · [Original chart code](" + CODE_URL + ")")
if len(tier_stats) > 1:
    first = tier_stats.loc[tier_stats["Budget_Tier"] == "$1–10M"]
    big = tier_stats.loc[tier_stats["Budget_Tier"] == "Over $50M"]
    if not first.empty and not big.empty:
        small_v = float(first["median_gross_multiple"].iloc[0])
        big_v = float(big["median_gross_multiple"].iloc[0])
        if small_v > big_v:
            comparison = "the $1–10 million films have a higher median gross-to-budget multiple"
        elif small_v < big_v:
            comparison = "the $50 million-plus films have a higher median gross-to-budget multiple"
        else:
            comparison = "the two budget groups have the same median multiple"
        st.markdown(
            f"**What this particular sample shows:** {comparison} "
            f"({small_v:.2f}× versus {big_v:.2f}×). This compares *relative gross*, "
            "not profit or the absolute size of the box office."
        )
st.write(
    "The unusually high multiple in the smallest budget group deserves caution: "
    "small samples and missing box-office records can exaggerate apparent success. "
    "This doesn't make small films a safer investment. An expensive movie may "
    "bring in vastly more money overall, and we can't see its full marketing, "
    "distribution or financing costs. Also, the dataset excludes films with "
    "missing reported grosses or budgets below $100,000—so obscure and "
    "unsuccessful movies may be underrepresented."
)

st.markdown('<div class="rule"></div>', unsafe_allow_html=True)
st.markdown('<div class="chapter">CHAPTER THREE / THE DOUBLE WIN</div>', unsafe_allow_html=True)
st.subheader("Can a genre deliver both strong ratings and box-office reach?")
st.write(
    "A high gross multiple alone isn't the entire story. What about audience "
    "reception? To look for both at once, I defined a **double win** as a film "
    "with a TMDB audience score of at least 7/10 *and* worldwide ticket "
    "revenue of at least twice its recorded production budget. The 2× line "
    "is only a comparison rule, NOT a profitability threshold. "
    "This is a stricter question: what share of films in each genre manage both?"
)

def parse_genres(value):
    if not isinstance(value, str):
        return []
    try:
        return [item["name"] for item in json.loads(value)]
    except (ValueError, TypeError, KeyError):
        return []

tmdb_financial["Genres_List"] = tmdb_financial["genres"].apply(parse_genres)
tmdb_financial["Double_Win"] = (
    tmdb_financial["Gross_Multiple"].ge(2) &
    tmdb_financial["vote_average"].ge(7)
)
genres = (
    tmdb_financial.explode("Genres_List")
    .dropna(subset=["Genres_List"])
)
genre_stats = (
    genres.groupby("Genres_List")
    .agg(films=("id", "size"),
         double_wins=("Double_Win", "sum"),
         median_budget=("budget", "median"))
    .reset_index()
    .rename(columns={"Genres_List": "Genre"})
)
genre_stats["Share"] = genre_stats["double_wins"] / genre_stats["films"]
genre_stats = genre_stats[genre_stats["films"] >= 40].sort_values("Share", ascending=False)
genre_plot = (
    alt.Chart(genre_stats)
    .mark_bar(color=BLUE, cornerRadiusEnd=3)
    .encode(
        x=alt.X("Share:Q", title="Share meeting both criteria",
                axis=alt.Axis(format=".0%")),
        y=alt.Y("Genre:N", sort="-x", title=None),
        tooltip=[
            alt.Tooltip("Genre:N", title="Genre"),
            alt.Tooltip("Share:Q", title="Double-win share", format=".1%"),
            alt.Tooltip("double_wins:Q", title="Films meeting both"),
            alt.Tooltip("films:Q", title="Qualifying films"),
            alt.Tooltip("median_budget:Q", title="Median budget ($)", format=",.0f")
        ]
    )
    .properties(height=440, title="Where do strong ratings and box-office multiples meet?")
    .configure_view(stroke=None)
    .configure_axis(labelFontSize=13, titleFontSize=13, gridOpacity=.12)
)
st.altair_chart(genre_plot, use_container_width=True, theme=None)
st.caption(
    "ORIGINAL CONTEXTUAL FIGURE 2 · TMDB 5000 Movies · Naman Behl · "
    "A film may belong to multiple genres; figures show each genre's share "
    "among eligible films with at least 40 examples."
)
st.markdown("**Source:** [TMDB 5000 dataset](" + TMDB_PAGE + ") · "
            "[CSV used](" + TMDB_URL + ") · [Original chart code](" + CODE_URL + ")")
if len(genre_stats):
    leader = genre_stats.iloc[0]
    st.markdown(
        f"**A standout in this historical sample:** **{leader['Genre']}** has "
        f"the highest share among the eligible genres, with "
        f"{int(leader['double_wins'])} of {int(leader['films'])} "
        f"films meeting both benchmarks ({leader['Share']:.0%}). "
        "That describes this sample—not a formula for future releases."
    )
st.write(
    "Genres are overlapping labels, so the same film may be counted in "
    "multiple genre groups. A higher share can reflect many things: "
    "which movies were recorded, how they were marketed, when they were "
    "released, or how audiences voted. It does not prove that choosing "
    "that genre will cause a movie to succeed."
)

st.markdown('<div class="rule"></div>', unsafe_allow_html=True)
st.markdown('<div class="chapter">FINAL CUT / WHAT THE DATA CAN SAY</div>', unsafe_allow_html=True)
st.subheader("Money buys scale. It doesn't buy certainty.")
st.write(
    "The first dataset makes something visible that budgets alone hide: "
    "films of different sizes can attract substantial worldwide ticket "
    "sales, while audience scores still vary across the chart. The "
    "independent TMDB sample lets us evaluate that tension more fairly "
    "by considering revenue relative to production cost and asking "
    "whether films also win over viewers. The answer is more nuanced "
    "than 'small is better' or 'big always wins.'"
)
st.write(
    "The bigger lesson for me is that a blockbuster is not one outcome. "
    "A studio can chase total revenue, a filmmaker can aim for an enthusiastic "
    "audience, and a small production can make a much larger gross relative "
    "to its budget. Those goals sometimes overlap—but the data give us "
    "good reasons not to assume they always do."
)

with st.expander("The evidence: sources, code, method and limitations"):
    st.markdown(
        "**Data 1 · Vega Movies:** [dataset documentation](" + DATA_PAGE + ") "
        "and [raw JSON](" + DATA_URL + "). This dataset has 3,201 historical "
        "records, with missing values and known data-quality limitations. "
        "The large interactive chart and its linked small charts use Vega only."
    )
    st.markdown(
        "**Data 2 · TMDB 5000 Movies:** [dataset listing](" + TMDB_PAGE + ") "
        "and the [exact public CSV used](" + TMDB_URL + "). "
        "The dataset provides a *separate* historical sample and supplies "
        "both supporting figures. IMDb and TMDB scores are not merged or "
        "treated as interchangeable."
    )
    st.markdown(
        "**Authorship and analysis:** All three figures are my own work "
        "for this project. See the [public Python / Altair source code](" + CODE_URL + ") "
        "for the complete data cleaning, calculations and chart definitions."
    )
    st.markdown(
        "**Filtering:** The core Vega chart includes positive worldwide gross, "
        "recorded production budget of at least $100,000, and valid IMDb scores, "
        "with reader-controlled genre and vote-count filters. TMDB figures require "
        "the same minimum recorded budget, positive worldwide gross, a valid "
        "0–10 TMDB vote score and at least 50 votes. Genre comparisons require "
        "40 or more qualifying films."
    )
    st.markdown(
        "**How to read gross ÷ budget:** This is an observable ticket-sales "
        "multiple, **not net profit, break-even, or investment return**. "
        "Cinema and distributor revenue splits, marketing, tax arrangements, "
        "financing and other costs are excluded. The 2× rule in the second "
        "contextual chart is a transparent research choice, not a standard "
        "industry break-even figure."
    )
    st.markdown(
        "**Scope and selection effects:** Both collections are historical and "
        "nonrandom. Their films and revenue records are incomplete; dollar "
        "values are not adjusted for inflation. Including only films with "
        "positive reported revenue may bias comparisons. The $100,000 floor "
        "avoids implausibly tiny recorded budgets but excludes some genuinely "
        "small films. No causal claim is made."
    )
    st.markdown(
        "**Attribution and permissions:** Vega's Movies page reports no "
        "specified file license. TMDB is attributed here and has "
        "[usage guidance](https://developer.themoviedb.org/docs/faq). "
        "The app analyzes the linked files rather than redistributing "
        "full copies or claiming broad reuse rights."
    )

st.caption("© 2026 Naman Behl · IS 445 Final Project 3.4 · Original charts · Data: Vega Movies & TMDB")
