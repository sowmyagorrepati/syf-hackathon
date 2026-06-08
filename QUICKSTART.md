# CallSense AI - Quick Start Guide

## 🚀 Installation & Setup (5 minutes)

### Step 1: Install Python Dependencies
```bash
pip install -r requirements.txt
```

**What gets installed:**
- Streamlit (UI framework)
- PyTorch (AI/ML framework)
- Transformers (Hugging Face models)
- Sentence Transformers (Embeddings)
- KeyBERT (Keyword extraction)
- Plotly (Interactive charts)
- Pandas & NumPy (Data processing)
- SQLite (Database)

### Step 2: Run the Application
```bash
streamlit run app.py
```

**First run:**
- Downloads AI models (~3GB) - Takes 2-5 minutes
- Creates SQLite database
- Opens http://localhost:8501 in your browser

### Step 3: Test with Sample Data
1. Click "Upload & Analyze"
2. Upload provided `sample_transcripts.csv`
3. Click "Start Analysis"
4. View results and dashboard

---

## 📋 What Gets Downloaded

**Models (first time only):**
- facebook/bart-large-mnli (1.6GB) - Intent classification
- ProsusAI/finbert (500MB) - Sentiment analysis
- sshleifer/distilbart-cnn-12-6 (1.2GB) - Summarization
- all-MiniLM-L6-v2 (22MB) - Embeddings

**Total: ~3.5GB download**

Models cached locally - no re-download on subsequent runs.

---

## 🎯 Key Features

### Upload Page
- Upload CSV, XLSX, or TXT files
- View upload summary
- Start analysis with one click
- See live processing logs

### Dashboard
- 6 KPI metric cards
- 6 interactive charts
- Real-time statistics
- Download-ready reports

### Pattern Discovery
- Keyword extraction
- Phrase patterns
- Complaint clustering
- Risk signal detection
- Emerging categories

### Review Queue
- Confidence-based filtering
- Mark transcripts as reviewed
- Download review batches
- Track review progress

### History
- All uploaded files listed
- View batch details
- Re-download analysis
- Delete old batches

---

## 📊 Analysis Output Per Transcript

For each transcript, the system generates:

```
Intent Category:        Account Closure | Payment Issue | Complaint | etc.
Root Cause:            Unsatisfied with Service | High Fees | etc.
Sentiment:             Positive | Neutral | Negative
Summary:               AI-generated 1-2 sentence summary
Confidence:            0-100% (Intent 60% + Sentiment 40%)
Keywords:              Top 5 extracted keywords
Review Required:       Yes/No (if confidence < 80%)
```

---

## 📁 Sample Data Provided

**sample_transcripts.csv** contains 20 realistic customer service calls:
- Account closures
- Payment issues
- Fraud reports
- Loan queries
- Product inquiries
- Complaints
- And more...

Perfect for testing and understanding the system!

---

## 🔧 System Requirements

**Minimum:**
- CPU: Dual-core processor
- RAM: 8GB
- Disk: 10GB (5GB for models, 5GB for database)
- OS: Windows 10+, macOS, or Linux

**Recommended:**
- CPU: Quad-core or better
- RAM: 16GB+
- GPU: NVIDIA CUDA-capable GPU (optional but much faster)
- Disk: 20GB SSD

---

## ⚡ Performance Tips

### Faster Processing
1. Use GPU if available (NVIDIA/CUDA)
2. Process in batches of 100-500
3. Use SSD storage

### Better Results
1. Clean transcripts before upload
2. Include full customer-agent exchanges
3. Keep consistent formatting
4. Review flagged items

### Storage
1. Export reports regularly
2. Delete old batches if disk space low
3. Database auto-optimizes

---

## 🐛 Troubleshooting

### Issue: "ModuleNotFoundError"
```bash
# Re-install requirements
pip install -r requirements.txt
```

### Issue: Out of Memory
- Close other applications
- Reduce batch size
- Use GPU if available
- Install CUDA version of PyTorch

### Issue: Very Slow Processing
- Normal for CPU (1-2 min per transcript)
- Install GPU version for 10x speedup
- Check task manager for other heavy processes

### Issue: Database Error
```bash
# Delete database and restart
rm callsense_ai.db
streamlit run app.py
```

### Issue: Port Already in Use
```bash
# Use different port
streamlit run app.py --server.port 8502
```

---

## 📈 Processing Time Estimates

| Batch Size | CPU Time | GPU Time |
|-----------|----------|----------|
| 10 transcripts | 20-30s | 5-10s |
| 50 transcripts | 2-3 min | 20-30s |
| 100 transcripts | 3-4 min | 30-40s |
| 500 transcripts | 15-20 min | 2-3 min |
| 1000 transcripts | 30-40 min | 4-6 min |

---

## 🔐 Security & Privacy

- **No cloud upload** - Everything stays local
- **No internet required** - After first model download
- **No API keys** - No third-party services
- **SQLite database** - Single encrypted file
- **Data on disk** - You control the data

---

## 📊 Sample Output

### Batch Processing Log
```
============================================================
BATCH PROCESSING STARTED
Batch ID: batch_a1b2c3d4_1702000000
Filename: sample_transcripts.csv
Total Transcripts: 20
============================================================

[1/6] Processing Transcript 1
[2/6] Intent Classified
Intent: Account Closure
Confidence: 91.25%
[3/6] Root Cause Identified
Reason: Unsatisfied with Service
[4/6] Sentiment Analysis Complete
Sentiment: Negative
[5/6] Summary Generated
Summary: Customer wants to close account due to service dissatisfaction...
[6/6] Pattern Extraction Complete
Keywords: account, close, unhappy, service, dissatisfied

... (repeats for each transcript) ...

============================================================
UPLOAD COMPLETED
Total Transcripts: 20
Review Queue: 3
============================================================
```

### Dashboard Overview
```
Total Calls:           245
Positive Calls:        89
Neutral Calls:         112
Negative Calls:        44
Review Queue:          12
Average Confidence:    87.3%
```

---

## 🎓 Learning Resources

### Hugging Face Models
- BART-Large-MNLI: https://huggingface.co/facebook/bart-large-mnli
- FinBERT: https://huggingface.co/ProsusAI/finbert
- Sentence-BERT: https://www.sbert.net

### Framework Documentation
- Streamlit: https://docs.streamlit.io
- Transformers: https://huggingface.co/transformers
- PyTorch: https://pytorch.org

---

## 📞 Common Questions

**Q: Why does first run take so long?**
A: Models (~3.5GB) download first time. Cached after. Subsequent runs are instant.

**Q: Can I use my own models?**
A: Yes! Edit model names in `analyzer.py`:
```python
INTENT_MODEL = "your-model-name"
```

**Q: How do I increase processing speed?**
A: Install GPU version:
```bash
pip install torch --index-url https://download.pytorch.org/whl/cu118
```

**Q: Can I export all data?**
A: Yes! Use Excel/CSV downloads or access SQLite directly.

**Q: How much disk space needed?**
A: ~5GB for models + 5GB for database = 10GB total minimum.

**Q: Can I run multiple instances?**
A: Yes, but use different ports:
```bash
streamlit run app.py --server.port 8501
streamlit run app.py --server.port 8502
```

---

## 🎯 Next Steps

1. ✅ Install requirements
2. ✅ Run app.py
3. ✅ Upload sample_transcripts.csv
4. ✅ Explore dashboard
5. ✅ Check review queue
6. ✅ View pattern discovery
7. ✅ Download reports

---

## 📞 Support

If issues persist:
1. Check README.md for detailed docs
2. Review terminal output for error messages
3. Verify system requirements met
4. Try sample data first

**Model loading issues?**
Check internet connection for first run model download.

**Database issues?**
Delete `callsense_ai.db` and restart app.

---

**CallSense AI - Production-ready. No API keys. No internet after setup. Pure local AI.**
