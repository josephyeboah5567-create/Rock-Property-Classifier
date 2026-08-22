"""
============================================================================
AI DOCUMENTATION (Vibe Coding Disclosure)
============================================================================
AI tools used:
    - Claude (Anthropic) — used inside claude.ai chat to design, write,
      and iterate on this Streamlit application end-to-end.

Key prompts given to the AI (representative examples):
    1. "Build a Streamlit rock property classifier for a petroleum
        engineering course. It needs a sidebar with porosity, permeability,
        lithology and water saturation inputs, a Plotly chart that updates
        live, a Pandas results table, and error handling for bad inputs."
    2. "Use the Rock Quality Index (RQI) and Flow Zone Indicator (FZI)
        method to classify reservoir rock quality into standard petro-
        physical classes (Very Poor -> Excellent), and show the current
        sample against a synthetic population on a log-log porosity vs
        permeability plot colored by class."
    3. "Add try/except error handling so that zero or negative porosity,
        permeability, or an out-of-range water saturation shows a
        st.warning() instead of crashing the app, and validate this with
        a few edge cases (phi=0, k=0, Sw=1.2)."

Most important thing I had to manually fix / verify:
    - The AI's first draft divided by (1 - porosity) and by porosity
      directly without guarding against porosity = 0 or porosity = 1,
      which caused a ZeroDivisionError. I manually added explicit range
      checks (0 < phi < 1) before the RQI/FZI calculation and wrapped the
      whole calculation block in a try/except so invalid sidebar inputs
      surface as an on-page st.warning() instead of crashing the app. I
      also manually verified the FZI class boundaries against standard
      petrophysics references (Amaefule et al., 1993) before using them.
============================================================================
"""

import streamlit as st
import numpy as np
import pandas as pd
import plotly.graph_objects as go

# ----------------------------------------------------------------------
# Page configuration
# ----------------------------------------------------------------------
st.set_page_config(
    page_title="Rock Property Classifier",
    page_icon="🪨",
    layout="wide",
)

# ----------------------------------------------------------------------
# Title, subtitle, instructions
# ----------------------------------------------------------------------
st.title("🪨 Rock Property Classifier")
st.subheader("Reservoir Rock Quality Estimation using RQI & FZI (Petrophysics)")

with st.expander("ℹ️ How to use this app (click to expand)", expanded=True):
    st.markdown(
        """
        This app estimates **reservoir rock quality** from basic petrophysical
        inputs using the **Rock Quality Index (RQI)** and **Flow Zone Indicator
        (FZI)** method (Amaefule et al., 1993), a standard technique in
        petroleum engineering for classifying reservoir rock into flow units.

        **Steps:**
        1. Use the **sidebar** to set porosity, permeability, lithology (grain
           density), and water saturation for your rock sample.
        2. The app calculates bulk density, RQI, normalized porosity, and FZI,
           then classifies the rock into a quality class (*Very Poor* to
           *Excellent*).
        3. The **chart** shows your sample plotted against a synthetic
           population of samples on a porosity–permeability crossplot,
           colored by rock quality class.
        4. The **table** below lists the synthetic population with all
           calculated properties, sortable for further inspection.
        5. Invalid inputs (e.g. zero porosity, zero permeability, water
           saturation outside 0–100%) will show a **warning message**
           instead of crashing the app.
        """
    )

st.divider()

# ----------------------------------------------------------------------
# Sidebar — interactive input controls
# ----------------------------------------------------------------------
st.sidebar.header("🎛️ Input Parameters")

porosity_pct = st.sidebar.slider(
    "Porosity, φ (%)",
    min_value=0.0, max_value=40.0, value=15.0, step=0.5,
    help="Fraction of void space in the rock, as a percentage.",
)

permeability_md = st.sidebar.number_input(
    "Permeability, k (mD)",
    min_value=0.0, max_value=5000.0, value=50.0, step=1.0,
    help="Rock's ability to transmit fluids, in millidarcies.",
)

lithology = st.sidebar.selectbox(
    "Lithology (rock type)",
    options=["Sandstone", "Limestone", "Dolomite", "Shale"],
    index=0,
    help="Determines grain (matrix) density used in bulk density calculation.",
)

water_saturation_pct = st.sidebar.slider(
    "Water Saturation, Sw (%)",
    min_value=0.0, max_value=100.0, value=35.0, step=1.0,
    help="Fraction of pore space occupied by water.",
)

n_samples = st.sidebar.number_input(
    "Synthetic population size (for chart/table)",
    min_value=10, max_value=500, value=120, step=10,
    help="Number of randomly generated comparison samples around your input.",
)

st.sidebar.markdown("---")
st.sidebar.caption(
    "Built with Streamlit • Petroleum Engineering coursework • "
    "Method: RQI/FZI (Amaefule et al., 1993)"
)

# Grain (matrix) density lookup, g/cc
GRAIN_DENSITY = {
    "Sandstone": 2.65,
    "Limestone": 2.71,
    "Dolomite": 2.87,
    "Shale": 2.75,
}
FLUID_DENSITY = 1.00  # g/cc, assume water/mud filtrate

# ----------------------------------------------------------------------
# Core calculation with error handling
# ----------------------------------------------------------------------
def classify_fzi(fzi):
    """Classify reservoir rock quality from Flow Zone Indicator."""
    if fzi < 0.5:
        return "Very Poor"
    elif fzi < 1.0:
        return "Poor"
    elif fzi < 2.0:
        return "Good"
    elif fzi < 5.0:
        return "Very Good"
    else:
        return "Excellent"


def compute_properties(phi_frac, k_md, grain_density, sw_frac):
    """
    Compute RQI, normalized porosity, FZI, bulk density and quality class.
    Raises ValueError for physically invalid inputs.
    """
    if phi_frac <= 0 or phi_frac >= 1:
        raise ValueError("Porosity must be strictly between 0% and 100%.")
    if k_md <= 0:
        raise ValueError("Permeability must be greater than 0 mD.")
    if sw_frac < 0 or sw_frac > 1:
        raise ValueError("Water saturation must be between 0% and 100%.")

    rqi = 0.0314 * np.sqrt(k_md / phi_frac)          # Rock Quality Index (microns)
    phi_z = phi_frac / (1 - phi_frac)                 # Normalized porosity
    fzi = rqi / phi_z                                  # Flow Zone Indicator
    bulk_density = grain_density * (1 - phi_frac) + FLUID_DENSITY * phi_frac
    rock_class = classify_fzi(fzi)

    return rqi, phi_z, fzi, bulk_density, rock_class


# ----------------------------------------------------------------------
# Run calculation for the user's single input sample (with error handling)
# ----------------------------------------------------------------------
phi_frac = porosity_pct / 100.0
sw_frac = water_saturation_pct / 100.0
grain_density = GRAIN_DENSITY[lithology]

calc_ok = True
try:
    rqi, phi_z, fzi, bulk_density, rock_class = compute_properties(
        phi_frac, permeability_md, grain_density, sw_frac
    )
except ValueError as e:
    calc_ok = False
    st.warning(f"⚠️ Invalid input — please adjust the sidebar values. Details: {e}")
except Exception as e:
    calc_ok = False
    st.warning(f"⚠️ Something went wrong while calculating rock properties: {e}")

# ----------------------------------------------------------------------
# Results — headline metrics
# ----------------------------------------------------------------------
if calc_ok:
    st.markdown("### 📊 Your Sample's Results")
    m1, m2, m3, m4, m5 = st.columns(5)
    m1.metric("RQI (μm)", f"{rqi:.3f}")
    m2.metric("Normalized φz", f"{phi_z:.3f}")
    m3.metric("FZI (μm)", f"{fzi:.3f}")
    m4.metric("Bulk Density (g/cc)", f"{bulk_density:.3f}")
    m5.metric("Rock Quality Class", rock_class)

st.divider()

# ----------------------------------------------------------------------
# Build synthetic population for chart + table
# ----------------------------------------------------------------------
st.markdown("### 📈 Porosity vs Permeability Crossplot")

rng = np.random.default_rng(42)

try:
    if n_samples <= 0:
        raise ValueError("Population size must be a positive integer.")

    # Generate porosity/permeability scattered around the user's inputs
    sample_phi_pct = np.clip(
        rng.normal(loc=porosity_pct, scale=8.0, size=int(n_samples)), 0.5, 39.9
    )
    # Permeability correlated loosely with porosity + noise, kept positive
    base_k = np.maximum(permeability_md, 0.1)
    sample_k_md = np.clip(
        base_k * (sample_phi_pct / max(porosity_pct, 1.0)) ** rng.normal(2.0, 0.5, int(n_samples))
        * rng.lognormal(mean=0.0, sigma=0.4, size=int(n_samples)),
        0.01, 5000,
    )

    records = []
    for phi_p, k in zip(sample_phi_pct, sample_k_md):
        try:
            r, pz, f, bd, cls = compute_properties(
                phi_p / 100.0, k, grain_density, sw_frac
            )
            records.append({
                "Porosity (%)": round(phi_p, 2),
                "Permeability (mD)": round(k, 2),
                "RQI (μm)": round(r, 3),
                "Normalized φz": round(pz, 3),
                "FZI (μm)": round(f, 3),
                "Bulk Density (g/cc)": round(bd, 3),
                "Rock Quality Class": cls,
            })
        except ValueError:
            continue  # skip any degenerate synthetic sample

    df = pd.DataFrame(records)

    if df.empty:
        st.warning("⚠️ No valid synthetic samples could be generated — try different inputs.")
    else:
        class_colors = {
            "Very Poor": "#8B0000",
            "Poor": "#E07B00",
            "Good": "#DAA520",
            "Very Good": "#2E8B57",
            "Excellent": "#1E90FF",
        }

        fig = go.Figure()
        for cls, color in class_colors.items():
            subset = df[df["Rock Quality Class"] == cls]
            if not subset.empty:
                fig.add_trace(go.Scatter(
                    x=subset["Porosity (%)"],
                    y=subset["Permeability (mD)"],
                    mode="markers",
                    name=cls,
                    marker=dict(size=8, color=color, opacity=0.7),
                ))

        if calc_ok:
            fig.add_trace(go.Scatter(
                x=[porosity_pct],
                y=[permeability_md],
                mode="markers",
                name="Your Sample",
                marker=dict(size=18, color="black", symbol="star",
                             line=dict(width=2, color="white")),
            ))

        fig.update_layout(
            xaxis_title="Porosity (%)",
            yaxis_title="Permeability (mD) [log scale]",
            yaxis_type="log",
            legend_title="Rock Quality Class",
            height=520,
            hovermode="closest",
            plot_bgcolor="white",
        )
        fig.update_xaxes(showgrid=True, gridcolor="lightgrey")
        fig.update_yaxes(showgrid=True, gridcolor="lightgrey")

        st.plotly_chart(fig, use_container_width=True)

        st.divider()
        st.markdown("### 📋 Synthetic Sample Population (Results Table)")
        st.caption(
            "Randomly generated samples scattered around your sidebar inputs, "
            "each classified using the same RQI/FZI method as your sample."
        )
        st.dataframe(df.sort_values("FZI (μm)", ascending=False), use_container_width=True)

        st.markdown("#### Class Distribution Summary")
        summary = (
            df["Rock Quality Class"]
            .value_counts()
            .reindex(["Very Poor", "Poor", "Good", "Very Good", "Excellent"])
            .fillna(0)
            .astype(int)
            .rename_axis("Rock Quality Class")
            .reset_index(name="Sample Count")
        )
        st.table(summary)

except ValueError as e:
    st.warning(f"⚠️ Could not generate the comparison chart/table. Details: {e}")
except Exception as e:
    st.warning(f"⚠️ Unexpected error while building the chart/table: {e}")

st.divider()
st.caption(
    "Reference: Amaefule, J.O., Altunbay, M., Tiab, D., Kersey, D.G. and Keelan, D.K. (1993). "
    "'Enhanced Reservoir Description: Using Core and Log Data to Identify Hydraulic (Flow) Units "
    "and Predict Permeability in Uncored Intervals/Wells.' SPE 26436."
)