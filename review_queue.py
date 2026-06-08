import streamlit as st
import pandas as pd
from database import get_review_queue, mark_reviewed, get_all_transcripts
from utils import export_to_excel, format_review_dataframe

PRIMARY_COLOR = "#2596be"
TEXT_COLOR = "#2596be"

def render_custom_css():
    """Render custom CSS"""
    st.markdown(f"""
    <style>
    .review-item {{
        background-color: white;
        border: 1px solid #c8e9f4;
        border-left: 5px solid {PRIMARY_COLOR};
        padding: 16px;
        margin: 12px 0;
        border-radius: 8px;
        box-shadow: 0 10px 24px rgba(37,150,190,0.08);
    }}
    
    .review-header {{
        color: {TEXT_COLOR};
        font-weight: bold;
        font-size: 24px;
        margin-bottom: 20px;
    }}
    
    .confidence-low {{
        background-color: #ffe6e6;
        color: #c0392b;
        padding: 5px 10px;
        border-radius: 8px;
        font-weight: bold;
    }}
    
    .confidence-medium {{
        background-color: #fff3cd;
        color: #f39c12;
        padding: 5px 10px;
        border-radius: 8px;
        font-weight: bold;
    }}
    </style>
    """, unsafe_allow_html=True)

def get_confidence_color(confidence: float) -> str:
    """Get color for confidence level"""
    if confidence < 60:
        return "🔴 Critical"
    elif confidence < 75:
        return "🟠 Medium"
    else:
        return "🟡 Low"

def show_review_queue():
    """Show review queue page"""
    render_custom_css()
    
    st.markdown(f"""
    <h1 style="color: {TEXT_COLOR}; border-bottom: 3px solid {PRIMARY_COLOR}; padding-bottom: 10px;">
        🔍 Review Queue
    </h1>
    """, unsafe_allow_html=True)
    
    from database import get_unique_filenames

    queue = get_review_queue()

    filenames = get_unique_filenames()

    selected_file = st.selectbox(
    "📁 Filter by File",
    ["All Files"] + filenames,
    key="review_file"
)

    if selected_file != "All Files":

     queue = [
        q for q in queue
        if q["filename"] == selected_file
    ]
    
    if not queue:
        st.success("✅ All transcripts have been reviewed! No items in the queue.")
        return
    
    st.markdown(f"""
    <p style="color: {TEXT_COLOR}; font-weight: bold; font-size: 16px;">
        {len(queue)} transcripts require review
    </p>
    """, unsafe_allow_html=True)
    
    col1, col2 = st.columns([3, 1])
    
    with col1:
        st.write("Filter by confidence level:")
        confidence_filter = st.radio("", ["All", "Critical (< 60%)", "Medium (60-75%)", "Low (75-80%)"], horizontal=True)
    
    with col2:
        if st.button("📥 Download Queue", use_container_width=True):
            excel_data = export_to_excel(queue)
            st.download_button(
    label="Download Excel",
    data=excel_data,
    file_name="review_queue.xlsx",
    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    use_container_width=True,
    key="review_queue_excel_download"
)
    st.divider()
    
    filtered_queue = queue
    if confidence_filter == "Critical (< 60%)":
        filtered_queue = [item for item in queue if item.get('confidence_score', 100) < 60]
    elif confidence_filter == "Medium (60-75%)":
        filtered_queue = [item for item in queue if 60 <= item.get('confidence_score', 100) < 75]
    elif confidence_filter == "Low (75-80%)":
        filtered_queue = [item for item in queue if 75 <= item.get('confidence_score', 100) < 80]
    
    for idx, item in enumerate(filtered_queue):
        transcript_id = item['id']
        call_id = item.get('call_id') or "N/A"
        transcript = item['transcript']
        category = item['category']
        root_cause = item['root_cause']
        sentiment = item['sentiment']
        confidence = item['confidence_score']
        
        st.markdown(f"""
        <div style="background-color: white; border: 1px solid #c8e9f4; border-left: 5px solid {PRIMARY_COLOR}; 
                    padding: 16px; margin: 12px 0; border-radius: 8px; 
                    box-shadow: 0 10px 24px rgba(37,150,190,0.08);">
            <p style="color: {TEXT_COLOR}; font-weight: bold; margin: 0;">
                Item #{idx + 1} - ID: {transcript_id} | Call ID: {call_id}
            </p>
            <p style="color: #666; margin: 5px 0;">
                <strong>Transcript:</strong> {transcript[:200]}...
            </p>
            <p style="color: #666; margin: 5px 0;">
                <strong>Category:</strong> {category} | 
                <strong>Root Cause:</strong> {root_cause} | 
                <strong>Sentiment:</strong> {sentiment}
            </p>
            <p style="color: #666; margin: 5px 0;">
                <strong>Confidence:</strong> <span style="background-color: #e9f6fb; color: {PRIMARY_COLOR}; 
                padding: 4px 10px; border-radius: 8px; font-weight: bold;">{confidence:.1f}%</span>
            </p>
        </div>
        """, unsafe_allow_html=True)
        
        col1, col2 = st.columns([4, 1])
        
        with col1:
            st.write("")
        
        with col2:
            if st.button("✅ Mark Reviewed", key=f"review_{transcript_id}", use_container_width=True):
                if mark_reviewed(transcript_id):
                    st.success("Marked as reviewed!")
                    st.rerun()
                else:
                    st.error("Failed to mark as reviewed")

def show_review_statistics():
    """Show review statistics"""
    render_custom_css()
    
    st.markdown(f"""
    <h2 style="color: {TEXT_COLOR};">Review Statistics</h2>
    """, unsafe_allow_html=True)
    
    all_transcripts = get_all_transcripts()
    
    total = len(all_transcripts)
    reviewed = sum(1 for t in all_transcripts if t.get('reviewed', False))
    pending = sum(1 for t in all_transcripts if t.get('review_required', False) and not t.get('reviewed', False))
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Total Transcripts", total)
    
    with col2:
        st.metric("Reviewed", reviewed)
    
    with col3:
        st.metric("Pending Review", pending)
    
    with col4:
        if total > 0:
            review_rate = (reviewed / total) * 100
            st.metric("Review Rate", f"{review_rate:.1f}%")

def show_review_page():
    """Show review page"""
    render_custom_css()
    
    show_review_statistics()
    st.divider()
    show_review_queue()
