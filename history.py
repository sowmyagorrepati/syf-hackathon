import streamlit as st
import pandas as pd
from database import get_all_uploads, get_transcripts_by_batch_id, delete_batch
from utils import export_to_excel
from datetime import datetime

PRIMARY_COLOR = "#2596be"
TEXT_COLOR = "#2596be"

def render_custom_css():
    """Render custom CSS"""
    st.markdown(f"""
    <style>
    .upload-history-header {{
        color: {TEXT_COLOR};
        font-weight: bold;
        font-size: 24px;
        margin-bottom: 20px;
    }}
    
    .action-button {{
        background-color: {PRIMARY_COLOR};
        color: white;
        padding: 8px 16px;
        border-radius: 8px;
        border: none;
        cursor: pointer;
        font-weight: 700;
    }}

    [data-testid="stHorizontalBlock"] {{
        align-items: center;
    }}
    </style>
    """, unsafe_allow_html=True)

def show_history():
    """Show upload history page"""
    render_custom_css()
    
    st.markdown(f"""
    <h1 style="color: {TEXT_COLOR}; border-bottom: 3px solid {PRIMARY_COLOR}; padding-bottom: 10px;">
        📁 Upload History
    </h1>
    """, unsafe_allow_html=True)
    
    uploads = get_all_uploads()
    
    if not uploads:
        st.info("No uploads yet. Go to Upload & Analyze to add transcripts.")
        return
    
    st.markdown(f"""
    <h3 style="color: {TEXT_COLOR}; margin-top: 20px;">Recent Uploads</h3>
    """, unsafe_allow_html=True)
    
    for upload in uploads:
        batch_id = upload['batch_id']
        filename = upload['filename']
        total_transcripts = upload['total_transcripts']
        upload_timestamp = upload['upload_timestamp']
        
        col1, col2, col3, col4, col5 = st.columns([2, 1, 1.5, 1.5, 1])
        
        with col1:
            st.write(f"**{filename}**")
            st.caption(f"Batch ID: {batch_id}")
        
        with col2:
            st.metric("Transcripts", total_transcripts)
        
        with col3:
            st.write(upload_timestamp)
        
        with col4:
            if st.button("📊 View", key=f"view_{batch_id}", use_container_width=True):
                st.session_state['view_batch_id'] = batch_id
                st.session_state['page'] = 'batch_details'
                st.rerun()
        
        with col5:
            if st.button("🗑️ Delete", key=f"delete_{batch_id}", use_container_width=True):
                if delete_batch(batch_id):
                    st.success(f"Deleted batch {batch_id}")
                    st.rerun()
                else:
                    st.error("Failed to delete batch")
        
        st.divider()

def show_batch_details():
    """Show detailed view of a batch"""
    render_custom_css()
    
    batch_id = st.session_state.get('view_batch_id')
    
    if not batch_id:
        st.error("No batch selected")
        return
    
    if st.button("← Back to History"):
        st.session_state['page'] = 'history'
        st.rerun()
    
    st.markdown(f"""
    <h1 style="color: {TEXT_COLOR}; border-bottom: 3px solid {PRIMARY_COLOR}; padding-bottom: 10px;">
        📄 Batch Details
    </h1>
    """, unsafe_allow_html=True)
    
    transcripts = get_transcripts_by_batch_id(batch_id)
    
    if not transcripts:
        st.info("No transcripts in this batch")
        return
    
    st.markdown(f"""
    <p style="color: {TEXT_COLOR}; font-weight: bold;">Batch ID: {batch_id}</p>
    <p style="color: {TEXT_COLOR}; font-weight: bold;">Total Records: {len(transcripts)}</p>
    """, unsafe_allow_html=True)
    
    df_display = pd.DataFrame({
        'Call ID': [t.get('call_id', '') for t in transcripts],
        'Transcript': [t.get('transcript', '')[:100] + '...' for t in transcripts],
        'Intent Category': [t.get('category', '') for t in transcripts],
        'Root Cause': [t.get('root_cause', '') for t in transcripts],
        'Sentiment': [t.get('sentiment', '') for t in transcripts],
        'Summary': [t.get('summary', '')[:60] + '...' for t in transcripts],
        'Confidence %': [f"{t.get('confidence_score', 0):.1f}%" for t in transcripts],
        'Review Required': ['Yes' if t.get('review_required', False) else 'No' for t in transcripts]
    })
    
    st.dataframe(df_display, use_container_width=True, hide_index=True)
    
    col1, col2 = st.columns(2)
    
    with col1:
        if st.button("📥 Download as Excel", use_container_width=True):
            excel_data = export_to_excel(transcripts)
            st.download_button(
    label="Download Excel Report",
    data=excel_data,
    file_name=f"batch_{batch_id}_report.xlsx",
    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    key=f"history_excel_download_{batch_id}"
)
    
    with col2:
        csv = df_display.to_csv(index=False)
        st.download_button(
    label="📥 Download as CSV",
    data=csv,
    file_name=f"batch_{batch_id}_report.csv",
    mime="text/csv",
    use_container_width=True,
    key=f"history_csv_download_{batch_id}"
)

def show_history_page():
    """Show history page"""
    render_custom_css()
    
    if 'view_batch_id' in st.session_state and st.session_state.get('page') == 'batch_details':
        show_batch_details()
    else:
        show_history()
