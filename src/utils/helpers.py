"""Configuration, theme and dataframe helpers."""
import pandas as pd


def apply_dark_theme():
    st_css = """
    <style>
    .stApp {background: radial-gradient(circle at 10% 0%, #17243b 0, #0b1220 42%, #080d17 100%); color:#e8eef8;}
    [data-testid="stSidebar"] {background:#0d1727; border-right:1px solid #26354b;}
    .hero {padding:1.5rem 1.7rem; margin:0 0 1.2rem 0; border:1px solid #263b58;
      border-radius:18px; background:linear-gradient(115deg,#152943,#111d31 58%,#17243b);}
    .hero h1 {font-size:2.25rem; margin:.25rem 0; color:#f4f7fb;}
    .hero h1 span {color:#67b7ff;}
    .hero p {color:#a9bad0; margin-bottom:0;}
    .eyebrow {font-size:.7rem; letter-spacing:.16em; color:#70c5ff; font-weight:700;}
    .news-card {padding:1rem 1.1rem; margin:.7rem 0; border-radius:13px; background:#111e30;
      border:1px solid #263950;}
    .news-meta {font-size:.75rem; color:#8da5c1; margin-bottom:.45rem;}
    .news-title {font-size:1.02rem; font-weight:700; color:#f1f6fc; margin-bottom:.35rem;}
    .news-desc {font-size:.88rem; color:#b8c6d8; margin-bottom:.55rem;}
    .news-card a {color:#72c1ff; text-decoration:none; font-weight:600;}
    .empty-state {text-align:center; padding:2.3rem; margin-top:1rem; border:1px dashed #344962;
      border-radius:16px; background:#101b2b; color:#b9c8da;}
    .footer {text-align:center; color:#71849d; font-size:.7rem; letter-spacing:.12em;
      padding:2rem 0 .5rem 0;}
    div[data-testid="stMetric"] {background:#111e30; padding:1rem; border:1px solid #263950; border-radius:12px;}
    .stButton button[kind="primary"] {background:#2479c9; border:0;}
    </style>
    """
    import streamlit as st
    st.markdown(st_css, unsafe_allow_html=True)


def article_dataframe(articles):
    rows = [{
        "Title": a["title"],
        "Description": a["description"],
        "Source": a["source"],
        "Published": a["published_at"],
        "URL": a["url"],
    } for a in articles]
    return pd.DataFrame(rows, columns=["Title", "Description", "Source", "Published", "URL"])
