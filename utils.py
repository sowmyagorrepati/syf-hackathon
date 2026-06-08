import pandas as pd
import io
import uuid
from datetime import datetime
from typing import List, Tuple, Optional
import os

def generate_batch_id() -> str:
    """Generate unique batch ID"""
    return f"batch_{uuid.uuid4().hex[:12]}_{int(datetime.now().timestamp())}"

def read_file(uploaded_file):
    """Read transcripts and preserve original dataframe"""

    try:
        filename = uploaded_file.name.lower()

        if filename.endswith(".csv"):

            df = pd.read_csv(uploaded_file)

        elif filename.endswith(".xlsx"):

            df = pd.read_excel(uploaded_file)

        elif filename.endswith(".txt"):

            content = uploaded_file.read().decode("utf-8")

            df = pd.DataFrame({
                "transcript": [
                    line.strip()
                    for line in content.split("\n")
                    if line.strip()
                ]
            })

        else:
            return None, [], False

        transcript_col = None

        for col in df.columns:

            if col.lower() in [
                "transcript",
                "text",
                "combined_customer",
                "combined",
                "conversation",
                "call_text"
            ]:
                transcript_col = col
                break

        if transcript_col is None:
            non_id_columns = [
                col for col in df.columns
                if str(col).strip().lower().replace("-", "_").replace(" ", "_")
                not in {"call_id", "callid", "id"}
            ]
            transcript_col = non_id_columns[-1] if non_id_columns else df.columns[-1]

        transcripts = (
            df[transcript_col]
            .fillna("")
            .astype(str)
            .tolist()
        )

        return df, transcripts, True

    except Exception as e:

        print(f"File reading error: {e}")

        return None, [], False
def export_to_excel(df_export):
    """
    Export original file +
    analysis columns
    """

    try:

        output = io.BytesIO()

        with pd.ExcelWriter(
            output,
            engine="openpyxl"
        ) as writer:

            df_export.to_excel(
                writer,
                sheet_name="Analysis",
                index=False
            )

            worksheet = writer.sheets["Analysis"]

            for column in worksheet.columns:

                max_length = 0

                column_letter = column[0].column_letter

                for cell in column:

                    try:
                        max_length = max(
                            max_length,
                            len(str(cell.value))
                        )
                    except:
                        pass

                worksheet.column_dimensions[
                    column_letter
                ].width = min(
                    max_length + 3,
                    50
                )

        output.seek(0)

        return output.getvalue()

    except Exception as e:

        print(
            f"Excel export error: {e}"
        )

        return b""
def format_dataframe_for_display(data: List[dict]) -> pd.DataFrame:
    """Format data for Streamlit display"""
    df_display = pd.DataFrame({
        'Call ID': [d.get('call_id', '') for d in data],
        'Transcript': [d.get('transcript', '')[:100] + '...' for d in data],
        'Intent Category': [d.get('category', '') for d in data],
        'Root Cause': [d.get('root_cause', '') for d in data],
        'Sentiment': [d.get('sentiment', '') for d in data],
        'Summary': [d.get('summary', '')[:80] + '...' for d in data],
        'Confidence %': [f"{d.get('confidence_score', 0):.1f}%" for d in data],
        'Review Required': ['Yes' if d.get('review_required', False) else 'No' for d in data]
    })
    
    return df_display

def format_review_dataframe(data: List[dict]) -> pd.DataFrame:
    """Format review queue for display"""
    df_review = pd.DataFrame({
        'ID': [d.get('id', '') for d in data],
        'Call ID': [d.get('call_id', '') for d in data],
        'Transcript': [d.get('transcript', '')[:100] + '...' for d in data],
        'Category': [d.get('category', '') for d in data],
        'Reason': [d.get('root_cause', '') for d in data],
        'Sentiment': [d.get('sentiment', '') for d in data],
        'Confidence %': [f"{d.get('confidence_score', 0):.1f}%" for d in data]
    })
    
    return df_review

def get_top_items(items: dict, top_n: int = 5) -> dict:
    """Get top N items from dictionary"""
    sorted_items = sorted(items.items(), key=lambda x: x[1], reverse=True)
    return dict(sorted_items[:top_n])

def get_sentiment_colors() -> dict:
    """Get color mapping for sentiments"""
    return {
        'Positive': '#2ecc71',
        'Neutral': '#95a5a6',
        'Negative': '#e74c3c'
    }

def get_category_colors() -> dict:
    """Get color mapping for categories"""
    return {
        'Account Closure': '#e74c3c',
        'Payment Issue': '#f39c12',
        'Complaint': '#e67e22',
        'Fraud Concern': '#c0392b',
        'Loan Query': '#3498db',
        'Product Inquiry': '#2ecc71',
        'Other': '#95a5a6'
    }

def extract_text_from_transcript(transcript: str, max_length: int = 1000) -> str:
    """Extract and clean text from transcript"""
    if not isinstance(transcript, str):
        return ""
    
    text = transcript.strip()
    if len(text) > max_length:
        text = text[:max_length]
    
    return text

def batch_process_status(current: int, total: int) -> str:
    """Generate processing status message"""
    percentage = (current / total) * 100 if total > 0 else 0
    return f"Processing transcript {current}/{total} ({percentage:.0f}%)"

def get_insight_text(value: str, label: str) -> str:
    """Generate insight text for cards"""
    if not value:
        return f"No data for {label}"
    return f"{label}: {value}"

def calculate_statistics(data: List[dict]) -> dict:
    """Calculate statistics from analysis data"""
    if not data:
        return {}
    
    df = pd.DataFrame(data)
    
    stats = {
        'total_records': len(df),
        'avg_confidence': df['confidence_score'].mean() if 'confidence_score' in df.columns else 0,
        'positive_count': len(df[df['sentiment'] == 'Positive']) if 'sentiment' in df.columns else 0,
        'negative_count': len(df[df['sentiment'] == 'Negative']) if 'sentiment' in df.columns else 0,
        'neutral_count': len(df[df['sentiment'] == 'Neutral']) if 'sentiment' in df.columns else 0,
        'review_required_count': len(df[df['review_required'] == True]) if 'review_required' in df.columns else 0,
    }
    
    if 'category' in df.columns:
        stats['top_categories'] = df['category'].value_counts().to_dict()
    
    if 'root_cause' in df.columns:
        stats['top_root_causes'] = df['root_cause'].value_counts().to_dict()
    
    return stats

def validate_transcript(transcript):
    try:

        if transcript is None:
            return False, "Empty"

        text = str(transcript).strip()

        if text.lower() in ["", "nan", "none", "null"]:
            return False, "Empty"

        return True, "Valid"

    except Exception:
        return False, "Invalid"

def format_confidence_for_display(confidence: float) -> str:
    """Format confidence score for display"""
    return f"{confidence:.1f}%"

def get_review_reason(confidence: float) -> str:
    """Get reason for review"""
    if confidence < 60:
        return "Low confidence - Expert review needed"
    elif confidence < 75:
        return "Medium confidence - Verification recommended"
    elif confidence < 80:
        return "Below threshold - Please review"
    else:
        return "Meets confidence threshold"

def paginate_data(data: List[dict], page: int = 1, page_size: int = 50) -> Tuple[List[dict], int]:
    """Paginate data"""
    total_pages = (len(data) + page_size - 1) // page_size
    start_idx = (page - 1) * page_size
    end_idx = start_idx + page_size
    
    return data[start_idx:end_idx], total_pages
