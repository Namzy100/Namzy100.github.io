# The Blockbuster Myth — IS 445 Final Project 3.4 Resubmission

**Author:** Naman Behl (individual project)

**Story:** Can smaller-budget movies succeed at the box office *and* with audiences? A public-facing Streamlit article responding to instructor feedback on the initial draft. Both sources apply a $100,000 minimum recorded production budget for the finance analysis.

## Dataset 1 — Main interactive visualization

Vega Movies: https://vega.github.io/vega-datasets/datasets/movies/

Source JSON: https://cdn.jsdelivr.net/npm/vega-datasets@1/data/movies.json

The central interactive chart directly compares production budget (horizontal axis), worldwide box-office revenue (vertical axis), and IMDb audience rating (dot color). Brush-selection updates genre counts and critic comparisons. A dashed reference line marks worldwide gross equal to budget, not profit. Hover reveals the movie-level figures.

## Dataset 2 — Independent supporting evidence

TMDB 5000 Movie Dataset: https://www.kaggle.com/datasets/tmdb/tmdb-movie-metadata

Public CSV mirror: https://raw.githubusercontent.com/vamshi121/TMDB-5000-Movie-Dataset/main/tmdb_5000_movies.csv

**Two new contextual figures based on this separate dataset:**
1. Median worldwide gross/budget multiple by production-budget tier.
2. Median audience score versus median gross/budget multiple by genre.

Both figures are originally computed in `app.py` and explicitly credited in the article. They are not reuses of the first dataset.

## Reproducibility / deployment

Main script: `final_project/blockbuster_streamlit/app.py`

Dependencies: `final_project/blockbuster_streamlit/requirements.txt`

Streamlit Community Cloud settings:
- Repo: `Namzy100/Namzy100.github.io`
- Branch: `main`
- Main file: `final_project/blockbuster_streamlit/app.py`

App: https://blockbuster-formula-is445.streamlit.app/

### Caveats

Both datasets are historical samples with incomplete financial information. Worldwide gross divided by production budget is not profit. Different platform scores aren't interchangeable. TMDB acknowledges noncommercial educational access with attribution; the Vega movie file's exact license is unspecified. This project links to the source files rather than redistributing the entire datasets.
