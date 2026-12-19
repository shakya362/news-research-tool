"""Reusable news article card rendering."""
import streamlit as st


def render_news_card(row):
    st.markdown(f"""
    <div class="news-card">
      <div class="news-meta">{row['Source']} · {row['Published']}</div>
      <div class="news-title">{row['Title']}</div>
      <div class="news-desc">{row['Description']}</div>
      <a href="{row['URL']}" target="_blank" rel="noopener noreferrer">Read original article ↗</a>
    </div>
    """, unsafe_allow_html=True)
