import streamlit as st
import pandas as pd
import numpy as np
import re
import io
import json
import ast

st.set_page_config(
    page_title="UC6 — Hreflang Mapping",
    page_icon="🌍",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;600&family=IBM+Plex+Sans:wght@300;400;500;600&display=swap');

html, body, [class*="css"] { font-family: 'IBM Plex Sans', sans-serif; }
.stApp { background-color: #0d1117; color: #e6edf3; }

[data-testid="stSidebar"] { background-color: #161b22; border-right: 1px solid #21262d; }
[data-testid="stSidebar"] * { color: #c9d1d9 !important; }
[data-testid="stSidebar"] label {
    color: #8b949e !important; font-size: 0.75rem !important;
    font-weight: 500 !important; text-transform: uppercase !important; letter-spacing: 0.06em !important;
}
[data-testid="stSidebar"] .stSelectbox > div > div {
    background-color: #0d1117; border: 1px solid #30363d; color: #e6edf3;
}
[data-testid="stSidebar"] .stTextInput > div > div > input {
    background-color: #0d1117; border: 1px solid #30363d; color: #e6edf3;
    font-family: 'IBM Plex Mono', monospace; font-size: 0.82rem;
}

h1 { font-family: 'IBM Plex Sans', sans-serif !important; font-weight: 600 !important; color: #e6edf3 !important; letter-spacing: -0.02em !important; }
h2, h3 { font-family: 'IBM Plex Sans', sans-serif !important; font-weight: 500 !important; color: #c9d1d9 !important; }

[data-testid="stFileUploader"] {
    background-color: #161b22; border: 1px dashed #30363d; border-radius: 6px; padding: 12px;
}
[data-testid="stFileUploader"] label {
    color: #8b949e !important; font-size: 0.75rem !important;
    text-transform: uppercase !important; letter-spacing: 0.06em !important;
}

.stButton > button {
    background-color: #1a7f5a !important; color: #fff !important;
    border: none !important; border-radius: 6px !important;
    font-family: 'IBM Plex Sans', sans-serif !important; font-weight: 600 !important;
    padding: 0.5rem 1.25rem !important;
}
.stButton > button:hover { background-color: #22a06b !important; }
.stDownloadButton > button {
    background-color: #238636 !important; color: #fff !important;
    border: none !important; border-radius: 6px !important;
    font-family: 'IBM Plex Sans', sans-serif !important; font-weight: 500 !important;
}

[data-testid="stMetric"] {
    background-color: #161b22; border: 1px solid #21262d; border-radius: 8px; padding: 16px 20px;
}
[data-testid="stMetricLabel"] { color: #8b949e !important; font-size: 0.75rem !important; text-transform: uppercase !important; letter-spacing: 0.06em !important; }
[data-testid="stMetricValue"] { color: #e6edf3 !important; font-family: 'IBM Plex Mono', monospace !important; font-size: 1.6rem !important; font-weight: 600 !important; }

[data-testid="stDataFrame"] { border: 1px solid #21262d; border-radius: 6px; }

.stAlert { border-radius: 6px !important; border-left-width: 3px !important; }
[data-testid="stInfo"] { background-color: #0d1f2d !important; border-left-color: #1a7f5a !important; color: #4ac99b !important; }
[data-testid="stSuccess"] { background-color: #0a2217 !important; border-left-color: #238636 !important; color: #3fb950 !important; }
[data-testid="stWarning"] { background-color: #231c00 !important; border-left-color: #e3b341 !important; color: #e3b341 !important; }
[data-testid="stError"] { background-color: #280d11 !important; border-left-color: #da3633 !important; color: #f85149 !important; }

hr { border-color: #21262d; }

code {
    font-family: 'IBM Plex Mono', monospace !important;
    background-color: #161b22 !important; color: #4ac99b !important;
    padding: 2px 6px !important; border-radius: 3px !important; font-size: 0.82em !important;
}

.section-bar {
    background: linear-gradient(90deg, #1a7f5a22, transparent);
    border-left: 3px solid #1a7f5a;
    padding: 8px 16px; border-radius: 0 6px 6px 0;
    margin: 20px 0 12px 0;
    font-size: 0.78rem; font-weight: 600; text-transform: uppercase;
    letter-spacing: 0.1em; color: #4ac99b;
}
</style>
""", unsafe_allow_html=True)

# ── SIDEBAR ──────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("### ⚙️ Configuration")
    st.markdown("---")

    st.markdown("**SOURCE LOCALE**")
    source_locale = st.text_input(
        "Source locale",
        value="en-US",
        help="The locale to treat as the source. All other locales will be matched to this.",
        label_visibility="collapsed"
    )

    st.markdown("**TOP-K SUGGESTIONS**")
    top_k = st.slider("Top-K suggestions per target locale", 1, 5, 2, label_visibility="collapsed")

    st.markdown("**MIN COSINE SIMILARITY**")
    min_sim = st.slider("Minimum similarity threshold", 0.0, 1.0, 0.0, 0.01, label_visibility="collapsed",
                        help="Filter out low-confidence matches. 0 = show all.")

    st.markdown("---")
    st.markdown("**COLUMN NAMES IN YOUR CSV**")
    locale_col_hint = st.text_input("Locale column", value="Locale")
    url_col_hint = st.text_input("URL column", value="URL")
    emb_col_hint = st.text_input("Embedding column", value="Embedding")

# ── HELPERS ──────────────────────────────────────────────────────────────────
def section(title):
    st.markdown(f'<div class="section-bar">{title}</div>', unsafe_allow_html=True)

def load_file(f):
    if f is None:
        return None
    try:
        if f.name.endswith(".csv"):
            return pd.read_csv(f)
        else:
            return pd.read_excel(f)
    except Exception as e:
        st.error(f"Could not read file: {e}")
        return None

def pick_col(df, hint, candidates):
    if hint and hint in df.columns:
        return hint
    for c in candidates:
        for col in df.columns:
            if col.strip().lower() == c.lower():
                return col
    return None

def parse_vec(x):
    if isinstance(x, (list, np.ndarray)):
        return np.array(x, dtype=np.float32)
    if isinstance(x, str):
        s = x.strip()
        for parser in (json.loads, ast.literal_eval):
            try:
                return np.array(parser(s), dtype=np.float32)
            except Exception:
                pass
        try:
            parts = [p for p in s.replace(",", " ").split() if p]
            return np.array([float(p) for p in parts], dtype=np.float32)
        except Exception:
            pass
    return None

def l2_normalize(vecs):
    X = np.vstack(vecs).astype("float32")
    norms = np.linalg.norm(X, axis=1, keepdims=True)
    norms[norms == 0] = 1.0
    return X / norms

def topk_indices(sim_row, k):
    k = min(k, len(sim_row))
    idx = np.argpartition(-sim_row, k)[:k]
    return idx[np.argsort(-sim_row[idx])]

# ── MAIN ─────────────────────────────────────────────────────────────────────
st.markdown("# 🌍 Hreflang Mapping")
st.markdown("Matches pages across locales using semantic similarity. Upload your SF embeddings export to get hreflang tag suggestions.")
st.markdown("---")

section("01 — Upload File")
st.markdown("**SF Embeddings Export** `required`")
st.caption("Screaming Frog → Bulk Export → AI Tab → Export  |  CSV must have Locale, URL, and Embedding columns")
emb_file = st.file_uploader("Drop embeddings file", type=["csv", "xlsx", "xls"], label_visibility="collapsed")

df = load_file(emb_file)

if df is not None:
    # Detect columns
    locale_col = pick_col(df, locale_col_hint, ["locale", "language", "lang", "market", "loc"])
    url_col    = pick_col(df, url_col_hint,    ["url", "page", "page_url", "link", "path"])
    emb_col    = pick_col(df, emb_col_hint,    ["embedding", "embeddings", "vector", "vectors", "embed"])

    missing = [name for name, val in [("Locale", locale_col), ("URL", url_col), ("Embedding", emb_col)] if val is None]
    if missing:
        st.error(f"Could not detect columns: {', '.join(missing)}. Update column name hints in the sidebar.")
        st.stop()

    c1, c2, c3, c4 = st.columns(4)
    c1.success(f"✓ {len(df):,} rows loaded")
    c2.info(f"Locale: `{locale_col}`")
    c3.info(f"URL: `{url_col}`")
    c4.info(f"Embedding: `{emb_col}`")

    # Parse vectors
    section("02 — Run Matching")

    locales_found = sorted(df[locale_col].astype(str).unique())
    st.caption(f"Locales detected: {', '.join(locales_found)}")

    if source_locale not in locales_found:
        st.error(f"Source locale '{source_locale}' not found. Locales in file: {locales_found}. Update in sidebar.")
        st.stop()

    run_btn = st.button("▶  Run Hreflang Matching")

    if run_btn:
        with st.spinner("Parsing embedding vectors..."):
            df["_vec"] = df[emb_col].apply(parse_vec)
            bad = df["_vec"].isna().sum()
            df = df[df["_vec"].notna()].reset_index(drop=True)
            if bad > 0:
                st.warning(f"Dropped {bad} rows with unparseable embeddings")

            # Check consistent dimensions
            dims = df["_vec"].map(len).value_counts()
            if len(dims) > 1:
                target_dim = dims.idxmax()
                dropped = (df["_vec"].map(len) != target_dim).sum()
                df = df[df["_vec"].map(len) == target_dim].reset_index(drop=True)
                st.warning(f"Dropped {dropped} rows with inconsistent vector dimensions (kept {target_dim}d)")
            else:
                target_dim = dims.index[0]

        st.caption(f"Embedding dimension: {target_dim}")

        with st.spinner("Building locale blocks..."):
            locale_blocks = {}
            for loc in locales_found:
                sub = df[df[locale_col].astype(str) == loc].reset_index(drop=True)
                if len(sub):
                    locale_blocks[loc] = {"df": sub, "X": l2_normalize(sub["_vec"].tolist())}

        with st.spinner(f"Computing similarity: {source_locale} → all other locales..."):
            rows_out = []
            src = locale_blocks[source_locale]
            src_df, Xs = src["df"], src["X"]

            for tgt_loc, tgt in locale_blocks.items():
                if tgt_loc == source_locale:
                    continue
                Xt = tgt["X"]
                sims = Xs @ Xt.T

                for i in range(sims.shape[0]):
                    src_url = src_df.loc[i, url_col]
                    sim_row = sims[i]
                    top_idx = topk_indices(sim_row, top_k)
                    for rank, j in enumerate(top_idx, start=1):
                        score = float(sim_row[j])
                        if score < min_sim:
                            continue
                        rows_out.append({
                            "source_locale": source_locale,
                            "source_url": src_url,
                            "target_locale": tgt_loc,
                            "target_url": tgt["df"].loc[j, url_col],
                            "rank": rank,
                            "cosine_similarity": round(score, 6),
                        })

        with st.spinner("Computing mutual top-1 flags..."):
            reverse_best = {}
            for tgt_loc, tgt in locale_blocks.items():
                if tgt_loc == source_locale:
                    continue
                rev_sims = tgt["X"] @ Xs.T
                best_idx = np.argmax(rev_sims, axis=1)
                for row_idx, en_idx in enumerate(best_idx):
                    tgt_url = tgt["df"].loc[row_idx, url_col]
                    reverse_best[(tgt_loc, tgt_url)] = src_df.loc[en_idx, url_col]

            out = pd.DataFrame(rows_out)
            if out.empty:
                st.error("No matches found. Check your source locale and similarity threshold.")
                st.stop()

            out["mutual_top1"] = out.apply(
                lambda r: "TRUE" if r["rank"] == 1 and reverse_best.get((r["target_locale"], r["target_url"])) == r["source_url"] else "FALSE",
                axis=1
            )

            out = out.sort_values(
                by=["mutual_top1", "cosine_similarity", "source_url", "target_locale", "rank"],
                ascending=[False, False, True, True, True]
            ).reset_index(drop=True)

        # ── RESULTS ──────────────────────────────────────────────────────
        section("03 — Results")

        mutual_count = (out["mutual_top1"] == "TRUE").sum()
        total = len(out)
        locales_covered = out["target_locale"].nunique()
        src_pages = out["source_url"].nunique()

        m1, m2, m3, m4 = st.columns(4)
        m1.metric("Total Suggestions", f"{total:,}")
        m2.metric("Mutual Top-1 Matches", f"{mutual_count:,}")
        m3.metric("Source Pages", f"{src_pages:,}")
        m4.metric("Target Locales", f"{locales_covered:,}")

        st.info("Filter to **mutual_top1 = TRUE** for the highest-confidence hreflang suggestions. These are pages where both locales rank each other as their best match.")

        st.markdown("")

        tab1, tab2 = st.tabs(["All Suggestions", "✅ Mutual Top-1 Only"])

        with tab1:
            st.dataframe(
                out,
                use_container_width=True,
                hide_index=True,
                column_config={
                    "cosine_similarity": st.column_config.ProgressColumn(
                        "Cosine Similarity", min_value=0, max_value=1, format="%.4f"
                    ),
                    "mutual_top1": st.column_config.TextColumn("Mutual Top-1"),
                    "rank": st.column_config.NumberColumn("Rank"),
                }
            )

        with tab2:
            mutual_df = out[out["mutual_top1"] == "TRUE"].reset_index(drop=True)
            if len(mutual_df):
                st.dataframe(
                    mutual_df,
                    use_container_width=True,
                    hide_index=True,
                    column_config={
                        "cosine_similarity": st.column_config.ProgressColumn(
                            "Cosine Similarity", min_value=0, max_value=1, format="%.4f"
                        ),
                        "mutual_top1": st.column_config.TextColumn("Mutual Top-1"),
                        "rank": st.column_config.NumberColumn("Rank"),
                    }
                )
            else:
                st.info("No mutual top-1 matches found. Try lowering the similarity threshold.")

        # ── DOWNLOADS ────────────────────────────────────────────────────
        st.markdown("")
        col1, col2 = st.columns(2)

        with col1:
            csv_all = out.to_csv(index=False).encode("utf-8")
            st.download_button(
                "⬇ Download All Suggestions",
                csv_all,
                "hreflang_suggestions_all.csv",
                "text/csv"
            )

        with col2:
            csv_mutual = mutual_df.to_csv(index=False).encode("utf-8") if len(mutual_df) else b""
            st.download_button(
                "⬇ Download Mutual Top-1 Only",
                csv_mutual,
                "hreflang_suggestions_mutual.csv",
                "text/csv",
                disabled=len(mutual_df) == 0
            )
