"""Reusable dashboard header and metric components."""
import streamlit as st


def render_header():
    st.markdown("""
    <div class="hero">
      <div class="eyebrow">AI-POWERED MARKET INTELLIGENCE · V2.1</div>
      <h1>Equity Research <span>Intelligence</span></h1>
      <p>News discovery · Market sentiment · Company intelligence · Research history</p>
    </div>
    """, unsafe_allow_html=True)


def render_metrics(total, sources, topic, latest):
    cols = st.columns(4)
    cols[0].metric("Articles retrieved", total)
    cols[1].metric("News sources", int(sources))
    cols[2].metric("Research topic", topic)
    cols[3].metric("Latest publication", str(latest)[:16] if latest else "—")
