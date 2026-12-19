"""V2.1 dark Streamlit News research dashboard."""
from datetime import date, timedelta
import streamlit as st
import pandas as pd

from services.ai_service import generate_research_summary
from services.sentiment_service import analyze_sentiment
from services.news_service import fetch_news, normalize_articles
from report_generator import build_pdf_report, build_csv
from utils.config import load_settings
from utils.helpers import apply_dark_theme, article_dataframe
from components.dashboard import render_header, render_metrics
from components.news_cards import render_news_card
from database.history_store import (
    init_db, save_search, list_saved_searches, delete_saved_search,
    save_research_run, list_research_runs,
)

settings = load_settings()
st.set_page_config(
    page_title="News Research Tool",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)
apply_dark_theme()
# Public dashboard: authentication intentionally disabled.
init_db()

if "articles" not in st.session_state:
    st.session_state.articles = []
if "research_summary" not in st.session_state:
    st.session_state.research_summary = ""
if "sentiment_results" not in st.session_state:
    st.session_state.sentiment_results = []
if "last_query" not in st.session_state:
    st.session_state.last_query = ""

render_header()

with st.sidebar:
    st.markdown("## 📊 Research Workspace")
    st.caption("Configure your news search")
    saved = list_saved_searches()
    saved_labels = ["— Choose a saved search —"] + [x["query"] for x in saved]
    picked = st.selectbox("Saved searches", saved_labels)
    default_query = picked if picked != saved_labels[0] else st.session_state.last_query or "Reliance Industries"
    query = st.text_input(
        "Company / industry / topic",
        value=default_query,
        placeholder="e.g. Tata Motors, banking sector",
    )
    col1, col2 = st.columns(2)
    with col1:
        start_date = st.date_input("From", value=date.today() - timedelta(days=7))
    with col2:
        end_date = st.date_input("To", value=date.today())
    page_size = st.slider("Maximum articles", 5, 50, 20, 5)

    model_options = [
        "openai/gpt-oss-120b",
        "openai/gpt-oss-20b",
        "llama-3.1-8b-instant",
    ]
    current_model = settings["groq_model"]
    default_index = model_options.index(current_model) if current_model in model_options else 0
    model_choice = st.selectbox("Groq model", model_options, index=default_index)
    custom_model = st.text_input("Or enter another model ID", placeholder="Optional: exact Groq model ID")
    settings["groq_model"] = custom_model.strip() or model_choice
    st.caption("Confirm model availability in your Groq account before use.")

    search_clicked = st.button("🔎  Fetch latest news", type="primary", use_container_width=True)
    save_search_clicked = st.button("☆ Save this search", use_container_width=True)
    if save_search_clicked:
        if query.strip():
            save_search(query.strip())
            st.success("Search saved.")
            st.rerun()
        else:
            st.warning("Enter a query before saving it.")

    st.divider()
    st.caption("API status")
    st.markdown(f"Groq: {'🟢 Configured' if settings['groq_api_key'] else '🔴 Missing key'}")
    st.markdown(f"NewsAPI: {'🟢 Configured' if settings['news_api_key'] else '🔴 Missing key'}")
    st.caption("Keep API credentials private.")

if search_clicked:
    if not query.strip():
        st.warning("Enter a company, industry or topic.")
    elif end_date < start_date:
        st.error("The end date must be on or after the start date.")
    else:
        try:
            with st.spinner("Collecting news articles from NewsAPI..."):
                raw = fetch_news(
                    query=query.strip(),
                    api_key=settings["news_api_key"],
                    from_date=start_date,
                    to_date=end_date,
                    page_size=page_size,
                    language="en",
                )
                st.session_state.articles = normalize_articles(raw)
                st.session_state.last_query = query.strip()
                st.session_state.research_summary = ""
                st.session_state.sentiment_results = []
                if st.session_state.articles:
                    save_research_run(
                        query.strip(), start_date, end_date,
                        st.session_state.articles,
                    )
            st.success(f"Retrieved {len(st.session_state.articles)} articles.")
        except Exception as exc:
            st.error(f"News retrieval failed: {type(exc).__name__}: {exc}")

articles = st.session_state.articles
tabs = st.tabs(["📌 Overview", "🧠 Sentiment", "🏢 Company Analysis", "🕘 Research History", "📤 Export"])

if not articles:
    st.info("Fetch news from the sidebar to populate your research workspace. You can also review past runs in Research History.")
else:
    df = article_dataframe(articles)
    total = len(articles)
    sources = df["Source"].nunique() if not df.empty else 0
    latest = df["Published"].max() if not df.empty else "—"
    render_metrics(total, sources, st.session_state.last_query, latest)

with tabs[0]:
    if articles:
        st.subheader("News overview")
        left, right = st.columns([1.5, 1])
        with left:
            st.markdown("#### Retrieved articles")
            source_options = ["All sources"] + sorted(df["Source"].dropna().unique().tolist())
            selected_source = st.selectbox("Filter by publisher", source_options)
            filtered = df if selected_source == "All sources" else df[df["Source"] == selected_source]
            for _, row in filtered.iterrows():
                render_news_card(row)
        with right:
            st.markdown("#### AI research brief")
            if st.button("✨ Generate research summary", use_container_width=True):
                try:
                    with st.spinner(f"Analyzing with {settings['groq_model']}..."):
                        st.session_state.research_summary = generate_research_summary(
                            st.session_state.last_query, articles, settings
                        )
                    save_research_run(
                        st.session_state.last_query, start_date, end_date, articles,
                        st.session_state.research_summary, st.session_state.sentiment_results,
                    )
                except Exception as exc:
                    st.error(f"Summary generation failed: {type(exc).__name__}: {exc}")
            if st.session_state.research_summary:
                st.markdown(st.session_state.research_summary)
            else:
                st.caption("Generate a grounded summary from retrieved article metadata.")
    else:
        st.info("No current articles loaded. Fetch news from the sidebar.")

with tabs[1]:
    st.subheader("News sentiment analysis")
    st.write("Classifies article tone as positive, neutral or negative. It is not a stock-price forecast.")
    if articles and st.button("🧠 Analyze article sentiment", type="primary"):
        try:
            with st.spinner(f"Analyzing sentiment with {settings['groq_model']}..."):
                st.session_state.sentiment_results = analyze_sentiment(articles, settings)
            save_research_run(
                st.session_state.last_query, start_date, end_date, articles,
                st.session_state.research_summary, st.session_state.sentiment_results,
            )
        except Exception as exc:
            st.error(f"Sentiment analysis failed: {type(exc).__name__}: {exc}")
    results = st.session_state.sentiment_results
    if results:
        sentiment_df = pd.DataFrame(results)
        counts = sentiment_df["sentiment"].value_counts()
        c1, c2, c3 = st.columns(3)
        c1.metric("Positive", int(counts.get("positive", 0)))
        c2.metric("Neutral", int(counts.get("neutral", 0)))
        c3.metric("Negative", int(counts.get("negative", 0)))
        st.bar_chart(counts.reindex(["positive", "neutral", "negative"], fill_value=0))
        st.dataframe(sentiment_df, use_container_width=True, hide_index=True)
    elif not articles:
        st.info("Fetch articles before running sentiment analysis.")
    else:
        st.info("Select Analyze article sentiment to classify the retrieved news.")

with tabs[2]:
    st.subheader("Company and competitor analysis")
    st.caption("Compares news coverage over the selected date range, not financial fundamentals.")
    company_col, competitor_col = st.columns(2)
    with company_col:
        company = st.text_input("Primary company", value=st.session_state.last_query, key="primary_company")
    with competitor_col:
        competitor = st.text_input("Competitor / peer", placeholder="e.g. Tata Motors", key="peer_company")
    if st.button("Compare company news", type="primary"):
        if not company.strip() or not competitor.strip():
            st.warning("Enter both a primary company and a competitor.")
        else:
            try:
                with st.spinner("Fetching company and competitor coverage..."):
                    p_raw = fetch_news(company, settings["news_api_key"], start_date, end_date, 15, "en")
                    c_raw = fetch_news(competitor, settings["news_api_key"], start_date, end_date, 15, "en")
                    st.session_state.company_comparison = {
                        company: normalize_articles(p_raw),
                        competitor: normalize_articles(c_raw),
                    }
            except Exception as exc:
                st.error(f"Company comparison failed: {type(exc).__name__}: {exc}")
    comparison = st.session_state.get("company_comparison", {})
    if comparison:
        cols = st.columns(2)
        for col, (name, items) in zip(cols, comparison.items()):
            with col:
                st.markdown(f"#### {name}")
                st.metric("Articles found", len(items))
                for item in items[:10]:
                    st.markdown(f"- [{item['title']}]({item['url']})")
    else:
        st.info("Enter two company names to compare their news coverage.")

with tabs[3]:
    st.subheader("Saved searches")
    saved_items = list_saved_searches()
    if saved_items:
        for item in saved_items:
            c1, c2 = st.columns([5, 1])
            c1.write(f"**{item['query']}**  ·  {item['created_at'][:19]}")
            if c2.button("Delete", key=f"delete_saved_{item['id']}"):
                delete_saved_search(item["id"])
                st.rerun()
    else:
        st.caption("No saved searches yet. Save a query from the sidebar.")

    st.divider()
    st.subheader("Historical research runs")
    runs = list_research_runs(limit=100)
    if runs:
        run_labels = [
            f"#{r['id']} · {r['query']} · {r['created_at'][:19]} · {len(r['articles'])} articles"
            for r in runs
        ]
        selected_run_label = st.selectbox("Choose a previous research run", run_labels)
        selected_run = runs[run_labels.index(selected_run_label)]
        st.markdown(f"**Date range:** {selected_run['from_date']} to {selected_run['to_date']}")
        st.markdown(f"**Articles captured:** {len(selected_run['articles'])}")
        if selected_run["summary"]:
            st.markdown("#### Saved AI summary")
            st.markdown(selected_run["summary"])
        if selected_run["sentiment"]:
            st.markdown("#### Saved sentiment results")
            st.dataframe(pd.DataFrame(selected_run["sentiment"]), use_container_width=True, hide_index=True)
        with st.expander("View historical article snapshot"):
            st.dataframe(article_dataframe(selected_run["articles"]), use_container_width=True, hide_index=True)
    else:
        st.info("Historical snapshots will appear after you fetch news.")

with tabs[4]:
    st.subheader("Export research")
    st.caption(f"Current topic: {st.session_state.last_query or '—'} · {len(articles)} articles")
    st.download_button(
        "⬇ Download news data (CSV)",
        data=build_csv(articles, st.session_state.sentiment_results),
        file_name="equity_research_news.csv",
        mime="text/csv",
        use_container_width=True,
        disabled=not articles,
    )
    pdf_bytes = build_pdf_report(
        query=st.session_state.last_query,
        articles=articles,
        summary=st.session_state.research_summary,
        sentiment=st.session_state.sentiment_results,
    )
    st.download_button(
        "⬇ Download research report (PDF)",
        data=pdf_bytes,
        file_name="equity_research_report.pdf",
        mime="application/pdf",
        use_container_width=True,
        disabled=not articles,
    )
    st.info("For a more complete PDF, generate the AI summary and sentiment analysis first.")

st.markdown('<div class="footer">EQUITY RESEARCH INTELLIGENCE V2.1 · STREAMLIT · NEWSAPI · LANGCHAIN · GROQ</div>', unsafe_allow_html=True)
