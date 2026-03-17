# Quick Start Guide - Email Phishing Detection

## Setup Steps

### 1. Train the Email Model (First Time Only)

```bash
python train_email_model.py
```

This will:
- Load the email dataset from `Dataset/email_phishing.csv`
- Train machine learning models (Naive Bayes & Logistic Regression)
- Save the best model as `email_model.pkl` and `email_vectorizer.pkl`

Expected output:
```
✅ Model training complete!
✅ Saved: email_model.pkl (Logistic Regression)
✅ Saved: email_vectorizer.pkl
```

### 2. Start the Flask Application

```bash
python app.py
```

You should see:
```
✅ Email phishing model loaded successfully
 * Running on http://127.0.0.1:5000
```

### 3. Open Your Browser

Navigate to: `http://127.0.0.1:5000`

## Using the Dashboard

### Email Analyzer Section
1. Click "Email Analyzer" in the sidebar
2. Paste email content in the text area
3. Click "Analyze Email"
4. View results:
   - Result: Phishing / Safe
   - Risk Level: High / Medium / Low
   - Confidence score
   - Keywords found

### URL Scanner Section
1. Click "Real-Time Scanner" in the sidebar
2. Enter a URL
3. Click "Scan Now"
4. View phishing detection results

### Reports Section
- View all scan history
- See statistics (total scans, threats detected, safe links)
- Review recent scans with timestamps

## Testing the Email Analyzer

Try these sample emails:

**Phishing Email:**
```
URGENT: Your account has been suspended. Verify your identity now 
by clicking this link or lose access forever. Your credit card 
information is required to confirm your account.
```

**Safe Email:**
```
Hi John, thanks for your email. I reviewed the document and it 
looks great. Let's schedule a meeting tomorrow at 3 PM to discuss 
the next steps.
```

## API Endpoints

### Scan Email
```bash
curl -X POST http://127.0.0.1:5000/api/scan-email \
  -H "Content-Type: application/json" \
  -d '{"email": "Your email content here"}'
```

Response:
```json
{
  "success": true,
  "result": "Phishing",
  "risk_level": "High",
  "message": "This email is identified as phishing with 95.2% confidence.",
  "keywords_found": 3,
  "confidence": "95.2%"
}
```

### Scan URL
```bash
curl -X POST http://127.0.0.1:5000/api/scan-url \
  -H "Content-Type: application/json" \
  -d '{"url": "https://example.com"}'
```

### Get Reports
```bash
curl http://127.0.0.1:5000/api/reports
```

### Get Threats
```bash
curl http://127.0.0.1:5000/api/threats
```

## Project Structure

```
├── app.py                          # Flask backend with ML integration
├── train_email_model.py            # Email model training script
├── templates/
│   └── index.html                  # Frontend dashboard
├── Dataset/
│   ├── email_phishing.csv          # Email training dataset
│   ├── phishing_site_urls.csv      # URL dataset
│   └── phishing_site_urls1.csv
├── phishing.pkl                    # URL detection model
├── vectorizer.pkl                  # URL vectorizer
├── email_model.pkl                 # Email detection model (generated)
├── email_vectorizer.pkl            # Email vectorizer (generated)
└── EMAIL_MODEL_SETUP.md            # Detailed setup guide
```

## Troubleshooting

### "Email model not loaded" error
- Run `python train_email_model.py` first
- Make sure `email_model.pkl` and `email_vectorizer.pkl` exist

### "FileNotFoundError: Dataset/email_phishing.csv"
- Check that the dataset file exists in the Dataset folder
- Verify the file name is correct

### Model accuracy is low
- Add more training data to `Dataset/email_phishing.csv`
- Ensure balanced dataset (equal phishing and safe emails)
- Retrain the model after adding data

## Next Steps

1. **Improve Dataset**: Add more real-world phishing and safe emails
2. **Retrain Model**: Run `train_email_model.py` after adding data
3. **Test Thoroughly**: Try various email types to validate accuracy
4. **Deploy**: Consider using a production database instead of in-memory storage

## Notes

- The system runs completely offline (no external APIs)
- All ML models are trained and stored locally
- Frontend already connects to the API endpoints
- No frontend modifications needed
