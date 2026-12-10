# The Blockbuster Myth — IS 445 Final Project 3.4

**Author:** Naman Behl (individual submission)  
**Live app:** https://blockbuster-formula-is445.streamlit.app/

## Editorial question

Does a bigger budget guarantee both stronger worldwide box-office revenue and better audience reception? Can lower-budget movies achieve comparable commercial multiples, and which genres most often meet both a commercial and reception benchmark?

This is a rebuilt public-facing data story, rather than the expert dashboard from Part 2.

## Narrative structure and visualizations

### Chapter 1: The three-way test (Vega Movies)

**Dataset:** https://vega.github.io/vega-datasets/datasets/movies/  
**Raw source:** https://cdn.jsdelivr.net/npm/vega-datasets@1/data/movies.json

- Main interactive scatter plot: X is production budget, Y is worldwide gross, and dot color is IMDb audience reception (7+ versus lower).
- Brushing selects films and updates two subordinate views: genre counts and IMDb-versus-Rotten-Tomatoes ratings.
- Genre and minimum vote-count widgets allow a second form of interaction.
- Dashed diagonal is gross equal to production budget; **not** a profitability threshold.
- Three film-level cards illustrate small-budget titles with high gross multiples and strong IMDb scores.

### Chapter 2: Budget versus relative revenue (TMDB)

**Independent source:** https://www.kaggle.com/datasets/tmdb/tmdb-movie-metadata  
**Exact CSV mirror used:** https://raw.githubusercontent.com/vamshi121/TMDB-5000-Movie-Dataset/main/tmdb_5000_movies.csv

- Original contextual figure 1: median worldwide gross divided by production budget across four budget tiers.
- Counts on hover; observed comparisons in the written story are calculated from the actual loaded data.

### Chapter 3: A combined commercial + audience benchmark (TMDB)

- Original contextual figure 2: by genre, share of eligible films meeting **both** (i) worldwide gross at least twice budget and (ii) TMDB audience rating 7/10 or higher.
- The 2× benchmark is a transparent comparative threshold, **not a profit claim**.
- Each genre needs at least 40 eligible films. Multi-genre films appear in multiple groups.
- The chart's highest qualifying genre and its underlying counts are inserted into the narrative directly from the data.

## Why this addresses feedback

Initial feedback identified two weaknesses: all contextual charts reused the primary data, and the overall project lacked a specific argument. The revised project:
1. Retains the original interactive dataset, but directly shows *budget vs worldwide box office vs audience reception*.
2. Introduces TMDB as a second, separately sourced dataset for **both** contextual figures.
3. Uses a single continuous narrative with clear chapter questions, concrete movie examples, dynamic evidence statements, and a conclusion on scale versus certainty.
4. Clearly explains filtering, sample sizes, source differences, limitations, and uncertainty; all original chart code is available in `app.py`.

## Scope, caveats, and interpretation

- **Revenue is not profit.** These datasets lack complete marketing, distribution, financing, exhibitor splits and other costs.
- Both samples are historical, nonrandom, incomplete and unadjusted for inflation.
- TMDB and IMDb user ratings aren't equivalent measures; they are not merged.
- Only films with positive reported gross and budget of at least $100,000 enter the financial visualizations. TMDB also requires at least 50 votes. These filters affect representativeness.
- Samples may contain overlapping film titles. “Separate dataset” describes independently sourced data, **not statistically independent observations**.
- Data and chart credits are included in the public article, with links to underlying raw data and this code.

## Run and deploy

Main script: `final_project/blockbuster_streamlit/app.py`

Dependencies: `final_project/blockbuster_streamlit/requirements.txt`

Repository: `Namzy100/Namzy100.github.io`  
Branch: `main`  
Streamlit main file: `final_project/blockbuster_streamlit/app.py`

Local:
```bash
pip install -r final_project/blockbuster_streamlit/requirements.txt
streamlit run final_project/blockbuster_streamlit/app.py
```

Copyright and source-use rights should be evaluated against the upstream providers' terms. Attribution does not create unrestricted reuse permission.
