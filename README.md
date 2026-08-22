# 🪨 Rock Property Classifier

A Streamlit web app that classifies reservoir rock quality from basic petrophysical
inputs — porosity, permeability, lithology, and water saturation — using the
industry-standard **Rock Quality Index (RQI)** and **Flow Zone Indicator (FZI)**
method (Amaefule et al., 1993). Users adjust inputs via an interactive sidebar and
instantly see updated results: key petrophysical metrics, an interactive Plotly
porosity-vs-permeability crossplot (colored by rock quality class) comparing the
user's sample against a synthetic sample population, and a sortable Pandas results
table summarizing the population's calculated properties and rock quality classes.
The app includes input validation so invalid values (e.g. zero porosity, zero
permeability, or an out-of-range water saturation) trigger an on-screen warning
instead of crashing.

**Live app URL:** https://YOUR-APP-NAME.streamlit.app  <!-- Replace after deploying -->

## Topic
**(c) Rock property classifier** — Petroleum Engineering coursework (Vibe Coding /
AI-assisted development assignment).

## Features
- Sidebar with 5 interactive controls: porosity slider, permeability number input,
  lithology selectbox, water saturation slider, and synthetic population size input.
- Live-updating Plotly crossplot (porosity vs. permeability, log scale, colored by
  rock quality class).
- Pandas results table of a synthetic sample population with RQI, FZI, bulk density,
  and rock quality class.
- Error handling via `try/except` and `st.warning()` for invalid inputs (no crashes).
- Title, subtitle, and step-by-step instructions on the main page.

## Running locally
```bash
pip install -r requirements.txt
streamlit run app.py
```

## Deployment
Deployed on **Streamlit Community Cloud**, connected directly to this public GitHub
repository (branch: `main`, main file: `app.py`).

## AI Documentation
See the comment block at the top of `app.py` for the AI tools used, key prompts, and
the most important manual fix/verification made to the AI-generated code.