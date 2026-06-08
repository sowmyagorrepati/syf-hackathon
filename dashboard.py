import streamlit as st
import plotly.graph_objects as go
import plotly.express as px
import pandas as pd
from database import get_dashboard_stats, get_sentiment_distribution, get_confidence_histogram, get_upload_activity, get_all_transcripts
from utils import get_top_items

PRIMARY_COLOR = "#b77900"
TEXT_COLOR = "#b77900"

def render_custom_css():
    """Render custom CSS for dashboard"""
    st.markdown(f"""
    <style>
    .main {{
        background-color: #f3f9fc;
    }}
    
    .metric-card {{
        background-color: white;
        border: 1px solid #f1d28a;
        border-top: 4px solid {PRIMARY_COLOR};
        border-radius: 8px;
        padding: 18px;
        margin: 10px 0;
        box-shadow: 0 10px 24px rgba(183,121,0,0.10);
    }}
    
    .metric-title {{
        color: {TEXT_COLOR};
        font-weight: bold;
        font-size: 14px;
    }}
    
    .metric-value {{
        color: {TEXT_COLOR};
        font-weight: bold;
        font-size: 28px;
    }}
    
    .insight-card {{
        background-color: white;
        border: 1px solid #f1d28a;
        border-left: 5px solid {PRIMARY_COLOR};
        padding: 16px;
        margin: 10px 0;
        border-radius: 8px;
        box-shadow: 0 10px 24px rgba(183,121,0,0.08);
    }}
    
    .dashboard-header {{
        color: {TEXT_COLOR};
        font-weight: bold;
        font-size: 24px;
        margin-bottom: 20px;
    }}
    
    [data-testid="stMetricValue"] {{
        color: {TEXT_COLOR} !important;
    }}

    [data-testid="stMetric"] {{
        border-color: #f1d28a;
        border-top-color: {PRIMARY_COLOR};
        box-shadow: 0 10px 24px rgba(183,121,0,0.10);
    }}

    [data-testid="stPlotlyChart"] {{
        background: white;
        border: 1px solid #f1d28a;
        border-radius: 8px;
        padding: 8px;
        box-shadow: 0 10px 24px rgba(183,121,0,0.08);
    }}
    </style>
    """, unsafe_allow_html=True)

def render_kpi_cards():
    """Render KPI cards"""
    stats = get_dashboard_stats()
    
    col1, col2, col3, col4, col5 = st.columns(5)
    
    with col1:
        st.metric(
            "Total Calls",
            stats['total_transcripts'],
            label_visibility="visible"
        )
    
    with col2:
        st.metric(
            "Positive Calls",
            stats['positive_count'],
            label_visibility="visible"
        )
    
    with col3:
        st.metric(
            "Neutral Calls",
            stats['neutral_count'],
            label_visibility="visible"
        )
    
    with col4:
        st.metric(
            "Negative Calls",
            stats['negative_count'],
            label_visibility="visible"
        )
    
    with col5:
        st.metric(
            "Review Queue",
            stats['review_queue_count'],
            label_visibility="visible"
        )
    
    col6, col7 = st.columns(2)
    
    with col6:
        st.metric(
            "Avg Confidence",
            f"{stats['avg_confidence']:.1f}%",
            label_visibility="visible"
        )

def render_category_distribution():
    """Render category distribution chart"""
    stats = get_dashboard_stats()
    
    if not stats['category_distribution']:
        st.info("No category data available")
        return
    
    df = pd.DataFrame(list(stats['category_distribution'].items()), columns=['Category', 'Count'])
    df = df.sort_values('Count', ascending=True)
    
    fig = px.bar(
    df,
    x='Count',
    y='Category',
    orientation='h',
    title="Category Distribution",
    color_discrete_sequence=[PRIMARY_COLOR],
    labels={'Count': 'Number of Transcripts', 'Category': 'Intent Category'}
)
    
    fig.update_layout(
        height=400,
        showlegend=False,
        hovermode='x unified',
        plot_bgcolor='rgba(0,0,0,0)',
        paper_bgcolor='white',
        font=dict(size=11),
        title_font_size=16,
        margin=dict(l=150, r=20, t=40, b=20)
    )
    
    st.plotly_chart(fig, use_container_width=True)

def render_sentiment_distribution():
    """Render sentiment distribution chart"""
    sentiment_dist = get_sentiment_distribution()
    
    if not sentiment_dist:
        st.info("No sentiment data available")
        return
    
    df = pd.DataFrame(list(sentiment_dist.items()), columns=['Sentiment', 'Count'])
    
    colors = {
        'Positive': '#2ecc71',
        'Neutral': '#95a5a6',
        'Negative': '#e74c3c'
    }
    
    fig = go.Figure(data=[go.Pie(
        labels=df['Sentiment'],
        values=df['Count'],
        hole=0.3,
        marker=dict(colors=[colors.get(s, PRIMARY_COLOR) for s in df['Sentiment']])
    )])
    
    fig.update_layout(
        title="Sentiment Distribution",
        height=400,
        showlegend=True,
        paper_bgcolor='white',
        font=dict(size=11),
        title_font_size=16
    )
    
    st.plotly_chart(fig, use_container_width=True)

def render_confidence_distribution():
    """Render confidence score distribution"""
    confidence_scores = get_confidence_histogram()
    
    if not confidence_scores:
        st.info("No confidence data available")
        return
    
    fig = go.Figure(data=[go.Histogram(
        x=confidence_scores,
        nbinsx=20,
        marker_color=PRIMARY_COLOR,
        hovertemplate='<b>Confidence Range</b><br>%{x:.1f}<br><b>Count</b>: %{y}<extra></extra>'
    )])
    
    fig.update_layout(
        title="Confidence Score Distribution",
        xaxis_title="Confidence Score (%)",
        yaxis_title="Number of Transcripts",
        height=400,
        showlegend=False,
        paper_bgcolor='white',
        plot_bgcolor='rgba(0,0,0,0)',
        font=dict(size=11),
        title_font_size=16,
        margin=dict(l=50, r=20, t=40, b=50)
    )
    
    st.plotly_chart(fig, use_container_width=True)

def render_top_root_causes():
    """Render top root causes chart"""
    stats = get_dashboard_stats()
    
    if not stats['root_cause_distribution']:
        st.info("No root cause data available")
        return
    
    top_causes = get_top_items(stats['root_cause_distribution'], 8)
    df = pd.DataFrame(list(top_causes.items()), columns=['Root Cause', 'Count'])
    df = df.sort_values('Count', ascending=True)
    
    fig = px.bar(
    df,
    x='Count',
    y='Root Cause',
    orientation='h',
    title="Top Root Causes",
    color_discrete_sequence=[PRIMARY_COLOR],
    labels={'Count': 'Frequency', 'Root Cause': 'Root Cause'}
)
    
    fig.update_layout(
        height=400,
        showlegend=False,
        hovermode='x unified',
        plot_bgcolor='rgba(0,0,0,0)',
        paper_bgcolor='white',
        font=dict(size=11),
        title_font_size=16,
        margin=dict(l=150, r=20, t=40, b=20)
    )
    
    st.plotly_chart(fig, use_container_width=True)

def render_monthly_trends():
    """Render monthly trends chart"""
    stats = get_dashboard_stats()
    
    if not stats['daily_trends']:
        st.info("No trend data available")
        return
    
    dates = sorted(stats['daily_trends'].keys())
    counts = [stats['daily_trends'][date] for date in dates]
    
    fig = go.Figure(data=[go.Scatter(
        x=dates,
        y=counts,
        mode='lines+markers',
        name='Transcripts',
        line=dict(color=PRIMARY_COLOR, width=3),
        marker=dict(size=8)
    )])
    
    fig.update_layout(
        title="Transcript Volume Trends",
        xaxis_title="Date",
        yaxis_title="Number of Transcripts",
        height=400,
        hovermode='x unified',
        paper_bgcolor='white',
        plot_bgcolor='rgba(0,0,0,0)',
        font=dict(size=11),
        title_font_size=16,
        margin=dict(l=50, r=20, t=40, b=50)
    )
    
    st.plotly_chart(fig, use_container_width=True)

def render_upload_activity():
    """Render upload activity chart"""
    upload_activity = get_upload_activity()
    
    if not upload_activity:
        st.info("No upload activity data available")
        return
    
    dates = sorted(upload_activity.keys())
    counts = [upload_activity[date] for date in dates]
    
    fig = go.Figure(data=[go.Scatter(
        x=dates,
        y=counts,
        mode='lines+markers',
        name='Uploads',
        line=dict(color=PRIMARY_COLOR, width=3),
        marker=dict(size=8),
        fill='tozeroy'
    )])
    
    fig.update_layout(
        title="Upload Activity",
        xaxis_title="Date",
        yaxis_title="Number of Uploads",
        height=400,
        hovermode='x unified',
        paper_bgcolor='white',
        plot_bgcolor='rgba(0,0,0,0)',
        font=dict(size=11),
        title_font_size=16,
        margin=dict(l=50, r=20, t=40, b=50)
    )
    
    st.plotly_chart(fig, use_container_width=True)

def render_executive_insights():
    """Render executive insights section"""
    stats = get_dashboard_stats()
    transcripts = get_all_transcripts()
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        top_category = max(stats['category_distribution'].items(), key=lambda x: x[1])[0] if stats['category_distribution'] else "N/A"
        st.markdown(f"""
        <div style="background-color: white; border: 1px solid #f1d28a; border-left: 5px solid {PRIMARY_COLOR}; padding: 16px; border-radius: 8px; box-shadow: 0 10px 24px rgba(183,121,0,0.08);">
            <p style="color: {TEXT_COLOR}; font-weight: bold; margin: 0;">Top Intent Category</p>
            <p style="font-size: 20px; color: {TEXT_COLOR}; margin: 5px 0;">{top_category}</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        top_cause = max(stats['root_cause_distribution'].items(), key=lambda x: x[1])[0] if stats['root_cause_distribution'] else "N/A"
        st.markdown(f"""
        <div style="background-color: white; border: 1px solid #f1d28a; border-left: 5px solid {PRIMARY_COLOR}; padding: 16px; border-radius: 8px; box-shadow: 0 10px 24px rgba(183,121,0,0.08);">
            <p style="color: {TEXT_COLOR}; font-weight: bold; margin: 0;">Top Root Cause</p>
            <p style="font-size: 20px; color: {TEXT_COLOR}; margin: 5px 0;">{top_cause}</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col3:
        negative_count = stats['negative_count']
        st.markdown(f"""
        <div style="background-color: white; border: 1px solid #f1d28a; border-left: 5px solid {PRIMARY_COLOR}; padding: 16px; border-radius: 8px; box-shadow: 0 10px 24px rgba(183,121,0,0.08);">
            <p style="color: {TEXT_COLOR}; font-weight: bold; margin: 0;">Negative Sentiment Count</p>
            <p style="font-size: 20px; color: #e74c3c; margin: 5px 0;">{negative_count}</p>
        </div>
        """, unsafe_allow_html=True)

def show_dashboard():

    render_custom_css()

    from database import (
        get_unique_filenames,
        get_transcripts_by_filename,
        get_latest_uploaded_filename
    )

    st.markdown(f"""
    <h1 style="color:{TEXT_COLOR}; border-bottom:3px solid {PRIMARY_COLOR}; padding-bottom:10px;">
        📊 Executive Dashboard
    </h1>
    """, unsafe_allow_html=True)

    filenames = get_unique_filenames()

    filter_option = st.selectbox(
        "📁 Select Data Source",
        ["All Uploads", "Latest Upload"] + filenames
    )

    if filter_option == "All Uploads":

        filtered_data = get_all_transcripts()

    elif filter_option == "Latest Upload":

        latest_file = get_latest_uploaded_filename()

        if latest_file:
            filtered_data = get_transcripts_by_filename(latest_file)
            st.info(f"Showing latest upload: {latest_file}")
        else:
            filtered_data = []

    else:

        filtered_data = get_transcripts_by_filename(filter_option)
        st.info(f"Showing file: {filter_option}")

    if not filtered_data:
        st.warning("No data found")
        return

    df = pd.DataFrame(filtered_data)

    # ---------------- KPI CARDS ---------------- #

    col1, col2, col3, col4, col5 = st.columns(5)

    with col1:
        st.metric("Total Calls", len(df))

    with col2:
        st.metric(
            "Positive",
            len(df[df["sentiment"] == "Positive"])
        )

    with col3:
        st.metric(
            "Neutral",
            len(df[df["sentiment"] == "Neutral"])
        )

    with col4:
        st.metric(
            "Negative",
            len(df[df["sentiment"] == "Negative"])
        )

    with col5:
        st.metric(
            "Review Queue",
            len(df[df["review_required"] == 1])
        )

    st.divider()

    # ---------------- EXECUTIVE INSIGHTS ---------------- #

    st.subheader("Executive Insights")

    col1, col2, col3 = st.columns(3)

    with col1:

        if "category" in df.columns and not df["category"].isna().all():

            top_category = (
                df["category"]
                .value_counts()
                .idxmax()
            )

            st.success(
                f"Top Intent Category:\n\n{top_category}"
            )

    with col2:

        if "root_cause" in df.columns and not df["root_cause"].isna().all():

            top_cause = (
                df["root_cause"]
                .value_counts()
                .idxmax()
            )

            st.info(
                f"Top Root Cause:\n\n{top_cause}"
            )

    with col3:

        negative_count = len(
            df[df["sentiment"] == "Negative"]
        )

        st.error(
            f"Negative Sentiment Calls:\n\n{negative_count}"
        )

    st.divider()

    # ---------------- ANALYTICS ---------------- #

    st.subheader("Analytics")

    col1, col2 = st.columns(2)

    # CATEGORY DISTRIBUTION

    with col1:

        if "category" in df.columns:

            category_counts = (
                df["category"]
                .value_counts()
                .reset_index()
            )

            category_counts.columns = [
                "Category",
                "Count"
            ]

            fig = px.bar(
                category_counts,
                x="Count",
                y="Category",
                orientation="h",
                title="Category Distribution",
                color_discrete_sequence=[PRIMARY_COLOR]
            )

            st.plotly_chart(
                fig,
                use_container_width=True
            )

    # SENTIMENT PIE

    with col2:

        if "sentiment" in df.columns:

            sentiment_counts = (
                df["sentiment"]
                .value_counts()
                .reset_index()
            )

            sentiment_counts.columns = [
                "Sentiment",
                "Count"
            ]

            fig = px.pie(
                sentiment_counts,
                names="Sentiment",
                values="Count",
                hole=0.4,
                title="Sentiment Distribution"
            )

            st.plotly_chart(
                fig,
                use_container_width=True
            )

    # ---------------- SECOND ROW ---------------- #

    col3, col4 = st.columns(2)

    # CONFIDENCE HISTOGRAM

    with col3:

        if "confidence_score" in df.columns:

            fig = px.histogram(
                df,
                x="confidence_score",
                nbins=20,
                title="Confidence Score Distribution"
            )

            st.plotly_chart(
                fig,
                use_container_width=True
            )

    # ROOT CAUSES

    with col4:

        if "root_cause" in df.columns:

            root_counts = (
                df["root_cause"]
                .value_counts()
                .head(10)
                .reset_index()
            )

            root_counts.columns = [
                "Root Cause",
                "Count"
            ]

            fig = px.bar(
                root_counts,
                x="Count",
                y="Root Cause",
                orientation="h",
                title="Top Root Causes",
                color_discrete_sequence=[PRIMARY_COLOR]
            )

            st.plotly_chart(
                fig,
                use_container_width=True
            )

    # ---------------- THIRD ROW ---------------- #

    col5, col6 = st.columns(2)

    with col5:

        if "created_at" in df.columns:

            temp_df = df.copy()

            temp_df["created_at"] = pd.to_datetime(
                temp_df["created_at"]
            )

            trend_df = (
                temp_df
                .groupby(
                    temp_df["created_at"].dt.date
                )
                .size()
                .reset_index(name="Count")
            )

            fig = px.line(
                trend_df,
                x="created_at",
                y="Count",
                markers=True,
                title="Transcript Volume Trends"
            )

            st.plotly_chart(
                fig,
                use_container_width=True
            )

    with col6:

        if "filename" in df.columns:

            upload_df = (
                df["filename"]
                .value_counts()
                .reset_index()
            )

            upload_df.columns = [
                "File",
                "Count"
            ]

            fig = px.bar(
                upload_df,
                x="File",
                y="Count",
                title="Upload Activity",
                color_discrete_sequence=[PRIMARY_COLOR]
            )

            st.plotly_chart(
                fig,
                use_container_width=True
            )
