# The Blockbuster Formula — Final Project 3.1

**Author:** Naman Behl (individual project)

A public-facing cinema data story made with Streamlit, Altair and Pandas for IS 445.

## Content
- Central interactive budget-versus-IMDb scatter plot with a selection brush that updates two charts
- Contextual visualization 1: median IMDb ratings across screenplay sources
- Contextual visualization 2: median worldwide gross-to-budget ratios by genre
- Narrative explanation, definitions, caveats and data citations

**Primary dataset:** https://vega.github.io/vega-datasets/datasets/movies/

**Raw data URL:** https://cdn.jsdelivr.net/npm/vega-datasets@1/data/movies.json

## Deployment
Use Streamlit Community Cloud with:
- Repository: Namzy100/Namzy100.github.io
- Branch: main
- Main file path: final_project/blockbuster_streamlit/app.py

Dependencies live next to app.py in requirements.txt.

Run locally:
pip install -r final_project/blockbuster_streamlit/requirements.txt
streamlit run final_project/blockbuster_streamlit/app.py

This is a public-facing continuation of Part 1 and Part 2. The dataset's license is unspecified by its host; use is framed as attributed educational analysis, not unrestricted redistribution.
