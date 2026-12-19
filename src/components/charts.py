"""Reusable sentiment chart rendering."""
import streamlit as st
import pandas as pd


def render_sentiment_chart(sentiment_results):
    if not sentiment_results:
        st.info("Run sentiment analysis to display the distribution.")
        return
    counts = pd.DataFrame(sentiment_results)["sentiment"].value_counts()
    st.bar_chart(counts.reindex(["positive", "neutral", "negative"], fill_value=0))
