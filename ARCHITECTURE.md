# CallSense AI - Architecture Documentation

## System Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                      Streamlit Frontend                          │
│  ┌──────────────┬──────────────┬──────────────┬───────────────┐  │
│  │ Upload Page  │  Dashboard   │   Patterns   │  Review Queue │  │
│  │              │  & Insights  │  Discovery   │  & History    │  │
│  └──────────────┴──────────────┴──────────────┴───────────────┘  │
└────────────────────────────┬────────────────────────────────────┘
                             │
┌────────────────────────────▼────────────────────────────────────┐
│                   Application Logic Layer                       │
│  ┌──────────────┬──────────────┬──────────────┬───────────────┐ │
│  │   app.py     │  analyzer.py │ dashboard.py │  pattern_     │ │
│  │  (routing)   │  (AI engine) │ (charts)     │  discovery.py │ │
│  │              │              │              │               │ │
│  │ history.py   │ review_      │ utils.py     │               │ │
│  │ (management) │ queue.py     │ (helpers)    │               │ │
│  └──────────────┴──────────────┴──────────────┴───────────────┘ │
└────────────────────────────┬────────────────────────────────────┘
                             │
┌────────────────────────────▼────────────────────────────────────┐
│                     AI/ML Layer                                 │
│  ┌──────────────┬──────────────┬──────────────┬───────────────┐ │
│  │Intent Class. │ Sentiment    │Summarization │ Embeddings &  │ │
│  │(BART-MNLI)   │ (FinBERT)    │(DistilBART)  │ KeyBERT       │ │
│  └──────────────┴──────────────┴──────────────┴───────────────┘ │
│  ┌──────────────┬──────────────┬──────────────┬───────────────┐ │
│  │ PyTorch      │ Transformers │Sentence-BERT │ Scikit-learn  │ │
│  │ Framework    │ Models       │ Framework    │ (Clustering)  │ │
│  └──────────────┴──────────────┴──────────────┴───────────────┘ │
└────────────────────────────┬────────────────────────────────────┘
                             │
┌────────────────────────────▼────────────────────────────────────┐
│                   Data Layer                                    │
│  ┌──────────────┬──────────────┬──────────────┐                │ │
│  │ database.py  │ SQLite DB    │ File Storage │                │ │
│  │ (DAL)        │ (callsense_  │ (exports)    │                │ │
│  │              │  ai.db)      │              │                │ │
│  └──────────────┴──────────────┴──────────────┘                │ │
└─────────────────────────────────────────────────────────────────┘
```

## Data Flow

### Upload & Analysis Flow

```
User Upload (CSV/XLSX/TXT)
        │
        ▼
Streamlit File Uploader (app.py)
        │
        ├─► File Validation (utils.py)
        │
        ├─► Extract Transcripts (utils.py)
        │
        ├─► Generate Batch ID (utils.py)
        │
        ▼
Create Upload Record (database.py)
        │
        ▼
For Each Transcript:
    ├─► CallAnalyzer.analyze_transcript()
    │   ├─► Intent Classification (BART-MNLI)
    │   ├─► Sentiment Analysis (FinBERT)
    │   ├─► Summarization (DistilBART)
    │   ├─► Root Cause Identification
    │   ├─► Keyword Extraction (KeyBERT)
    │   └─► Confidence Scoring
    │
    └─► Save Transcript Record (database.py)
            │
            └─► Store in SQLite with analysis results
```

### Dashboard Data Flow

```
User views Dashboard
        │
        ▼
show_dashboard() (dashboard.py)
        │
        ├─► get_dashboard_stats() (database.py)
        │   └─► Query aggregated statistics
        │
        ├─► Render KPI Cards
        │   ├─► Total Calls
        │   ├─► Sentiment breakdown
        │   ├─► Review Queue
        │   └─► Average Confidence
        │
        ├─► Render Charts (Plotly)
        │   ├─► Category Distribution
        │   ├─► Sentiment Distribution
        │   ├─► Confidence Histogram
        │   ├─► Root Causes
        │   ├─► Monthly Trends
        │   └─► Upload Activity
        │
        └─► Display Executive Insights
```

### Pattern Discovery Flow

```
User views Pattern Discovery
        │
        ▼
show_pattern_discovery() (pattern_discovery.py)
        │
        ├─► Load all transcripts (database.py)
        │
        ├─► Keywords Tab
        │   └─► extract_word_patterns() → Plotly Bar Chart
        │
        ├─► Phrases Tab
        │   └─► extract_phrase_patterns() → Plotly Bar Chart
        │
        ├─► Clusters Tab
        │   ├─► CallAnalyzer.get_embeddings_batch()
        │   ├─► KMeans Clustering (scikit-learn)
        │   └─► Plotly Bar Chart
        │
        ├─► Risk Signals Tab
        │   ├─► identify_risk_signals()
        │   └─► Plotly Bar Chart
        │
        └─► Emerging Categories Tab
            ├─► identify_emerging_categories()
            └─► Plotly Bar Chart
```

## Module Responsibilities

### app.py
**Purpose:** Main application entry point and routing
- Initialize session state
- Database initialization
- Navigation routing
- Page rendering
- File upload handling
- Analysis orchestration

**Key Functions:**
- `initialize_session_state()` - Setup Streamlit state
- `show_upload_page()` - Render upload interface
- `analyze_transcripts()` - Orchestrate analysis
- `main()` - Main application loop

### database.py
**Purpose:** Data persistence and retrieval
- SQLite connection management
- Table schema definition
- CRUD operations
- Aggregation queries
- Statistics calculation

**Key Tables:**
- `uploads` - Upload metadata
- `transcripts` - Analysis results
- `analysis_metadata` - Additional metrics

**Key Functions:**
- `init_database()` - Schema initialization
- `save_transcript()` - Store analysis
- `get_dashboard_stats()` - Aggregated stats
- `get_review_queue()` - Filter for review

### analyzer.py
**Purpose:** AI/ML analysis engine
- Model loading and management
- Inference execution
- Analysis orchestration

**Key Models:**
- facebook/bart-large-mnli (Intent)
- ProsusAI/finbert (Sentiment)
- sshleifer/distilbart-cnn-12-6 (Summarization)
- all-MiniLM-L6-v2 (Embeddings)

**Key Methods:**
- `classify_intent()` - Zero-shot classification
- `analyze_sentiment()` - FinBERT inference
- `generate_summary()` - Abstractive summarization
- `extract_keywords()` - KeyBERT extraction
- `identify_root_cause()` - Pattern matching
- `analyze_transcript()` - Complete analysis

### dashboard.py
**Purpose:** Visualization and insights
- KPI card rendering
- Chart generation
- Styling and theming
- Executive insights

**Key Visualizations:**
- Metric cards (Streamlit)
- Bar charts (Plotly)
- Donut charts (Plotly)
- Histograms (Plotly)
- Line charts (Plotly)

### pattern_discovery.py
**Purpose:** Advanced analytics and clustering
- Keyword extraction
- Phrase pattern detection
- Complaint clustering
- Risk signal identification
- Emerging category detection

**Key Algorithms:**
- Counter-based frequency analysis
- KMeans clustering (scikit-learn)
- Embedding-based similarity
- Pattern matching

### review_queue.py
**Purpose:** Quality assurance workflow
- Review item filtering
- Status tracking
- Download management
- Statistics tracking

**Key Functions:**
- `show_review_queue()` - Display review items
- `show_review_statistics()` - Review progress
- Confidence-based filtering

### history.py
**Purpose:** Upload management
- Historical record display
- Batch detail viewing
- Data deletion
- Export functionality

**Key Functions:**
- `show_history()` - List all uploads
- `show_batch_details()` - View batch records
- Download and export options

### utils.py
**Purpose:** Utility functions
- File reading
- Data formatting
- Color mapping
- Statistics calculation
- Export functionality

**Key Functions:**
- `read_file()` - Multi-format file reading
- `export_to_excel()` - XLSX export
- `format_dataframe_for_display()` - UI formatting
- `calculate_statistics()` - Stats computation

## Database Schema

### uploads Table
```sql
CREATE TABLE uploads (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    batch_id TEXT UNIQUE NOT NULL,        -- Unique batch identifier
    filename TEXT NOT NULL,                -- Original filename
    total_transcripts INTEGER NOT NULL,    -- Count of transcripts
    upload_timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

### transcripts Table
```sql
CREATE TABLE transcripts (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    batch_id TEXT NOT NULL,               -- Foreign key to uploads
    filename TEXT NOT NULL,                -- Source filename
    transcript TEXT NOT NULL,              -- Full conversation
    category TEXT,                         -- Classified intent
    root_cause TEXT,                       -- Identified root cause
    sentiment TEXT,                        -- Sentiment label
    summary TEXT,                          -- AI-generated summary
    confidence_score REAL,                 -- Overall confidence %
    review_required BOOLEAN DEFAULT 0,     -- Needs review? (< 80%)
    reviewed BOOLEAN DEFAULT 0,            -- Already reviewed?
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (batch_id) REFERENCES uploads(batch_id)
);
```

## API Reference

### CallAnalyzer

```python
class CallAnalyzer:
    def __init__(self)
    def classify_intent(transcript: str) -> Tuple[str, float]
    def analyze_sentiment(transcript: str) -> Tuple[str, float]
    def generate_summary(transcript: str) -> str
    def extract_keywords(transcript: str, top_n: int) -> List[str]
    def identify_root_cause(transcript: str, intent: str) -> str
    def calculate_confidence(intent_score: float, sentiment_score: float) -> float
    def analyze_transcript(transcript: str) -> Dict[str, Any]
    def get_embedding(text: str) -> np.ndarray
    def get_embeddings_batch(texts: List[str]) -> np.ndarray
```

### Database Functions

```python
# Initialization
def init_database()

# Write Operations
def save_upload(batch_id: str, filename: str, total: int) -> bool
def save_transcript(...) -> bool
def mark_reviewed(transcript_id: int) -> bool
def delete_batch(batch_id: str) -> bool

# Read Operations
def get_all_transcripts(batch_id: Optional[str]) -> List[Dict]
def get_all_uploads() -> List[Dict]
def get_upload_by_batch_id(batch_id: str) -> Optional[Dict]
def get_transcripts_by_batch_id(batch_id: str) -> List[Dict]
def get_review_queue() -> List[Dict]
def get_dashboard_stats() -> Dict[str, Any]
def get_sentiment_distribution() -> Dict[str, int]
def get_confidence_histogram() -> List[float]
def get_upload_activity() -> Dict[str, int]
```

## Configuration

### Model Selection (analyzer.py)
```python
INTENT_CATEGORIES = [
    "Account Closure",
    "Payment Issue",
    "Complaint",
    "Fraud Concern",
    "Loan Query",
    "Product Inquiry",
    "Other"
]

INTENT_MODEL = "facebook/bart-large-mnli"
SENTIMENT_MODEL = "ProsusAI/finbert"
SUMMARIZATION_MODEL = "sshleifer/distilbart-cnn-12-6"
EMBEDDING_MODEL = "all-MiniLM-L6-v2"
```

### Styling (dashboard.py)
```python
PRIMARY_COLOR = "#2596be"
TEXT_COLOR = "#2596be"
```

### Database (database.py)
```python
DB_FILE = "callsense_ai.db"
```

## Confidence Scoring Formula

```
Intent_Score = BART-MNLI confidence (0-1)
Sentiment_Score = FinBERT confidence (0-1)

Confidence = (Intent_Score * 0.6 + Sentiment_Score * 0.4) * 100

Review Required = Confidence < 80.0
```

## Processing Pipeline

For each transcript:

1. **Input Validation** (10ms)
   - Check length > 10 chars
   - Validate UTF-8 encoding

2. **Intent Classification** (500ms)
   - Tokenize with BART tokenizer
   - Zero-shot classification against 7 categories
   - Return top category + confidence

3. **Sentiment Analysis** (200ms)
   - Tokenize with BERT tokenizer
   - FinBERT inference
   - Return sentiment + confidence

4. **Root Cause Identification** (50ms)
   - Pattern matching against root cause keywords
   - Return matched cause or "General Issue"

5. **Summarization** (1000ms)
   - Truncate to 1024 tokens
   - Generate abstractive summary
   - Return 30-150 token summary

6. **Keyword Extraction** (300ms)
   - KeyBERT extraction
   - Return top 5 keywords

7. **Confidence Calculation** (5ms)
   - Weighted average of intent & sentiment
   - Convert to percentage (0-100)

8. **Review Assessment** (1ms)
   - Check if confidence < 80%
   - Set review_required flag

**Total: ~2 seconds per transcript (CPU)**
**With GPU: ~0.5 seconds per transcript**

## Error Handling

### Model Loading Errors
- Caught in CallAnalyzer.__init__()
- Fall back to alternative models if available
- Print error messages to console

### File Reading Errors
- Validate file format in read_file()
- Return empty list on failure
- Display error message to user

### Database Errors
- Try-except in all DB operations
- Return False on failure
- Log error message to console

### Analysis Errors
- Try-except around each AI task
- Return default values on failure
- Continue processing other transcripts

## Performance Optimizations

### Batch Processing
- Multiple transcripts processed sequentially
- GPU processing much faster than CPU
- Embedding batching reduces memory usage

### Caching
- Models loaded once in session
- Cached in memory
- No re-download within session

### Database
- Indexed batch_id for fast queries
- Batch inserts where possible
- Aggregations calculated on-demand

### UI Responsiveness
- Progress bar updates
- Spinner during loading
- Status text for feedback

## Scalability Considerations

### Current Limitations
- Single-threaded processing
- 8GB RAM minimum
- SQLite: ~10M records before slowdown
- UI renders all data (no pagination yet)

### Future Improvements
- Parallel transcript processing
- Distributed model serving
- PostgreSQL for large datasets
- Pagination in UI
- Caching layer (Redis)
- Queue system (Celery)
- API endpoints (FastAPI)

---

**Architecture Version:** 1.0
**Last Updated:** December 2024
