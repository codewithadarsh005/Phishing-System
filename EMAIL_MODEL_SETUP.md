# Email Phishing Detection - ML Model Setup

## Overview
This guide explains how to train and use the machine learning model for email phishing detection.

## Dataset

### Location
Place your email phishing dataset at: `Dataset/email_phishing.csv`

### Required Format
The CSV file must contain two columns:
- `text`: The email content (string)
- `label`: The classification label (either "phishing" or "safe")

Example:
```csv
text,label
"Congratulations! You won $1000000. Click here now!",phishing
"Hi John, thanks for your email. I'll get back to you soon.",safe
```

### Sample Dataset
A sample dataset with 100 emails has been provided in `Dataset/email_phishing.csv`.

For better accuracy, you can:
1. Add more emails to the existing dataset
2. Use a larger public dataset like:
   - Enron Email Dataset
   - SpamAssassin Public Corpus
   - Kaggle Email Spam datasets

## Training the Model

### Step 1: Install Required Libraries
```bash
pip install pandas scikit-learn
```

### Step 2: Run Training Script
```bash
python train_email_model.py
```

### What the Script Does:
1. Loads the email dataset from `Dataset/email_phishing.csv`
2. Preprocesses the text (removes URLs, emails, punctuation)
3. Vectorizes text using TfidfVectorizer
4. Trains two models:
   - Multinomial Naive Bayes
   - Logistic Regression
5. Evaluates both models and selects the best one
6. Saves the trained model and vectorizer:
   - `email_model.pkl`
   - `email_vectorizer.pkl`

### Expected Output:
```
Loading email dataset...
Dataset shape: (100, 2)
Preprocessing text data...
Training Multinomial Naive Bayes model...
Naive Bayes Accuracy: 0.95
Training Logistic Regression model...
Logistic Regression Accuracy: 0.97
Selected: Logistic Regression (Accuracy: 0.97)
✅ Model training complete!
✅ Saved: email_model.pkl
✅ Saved: email_vectorizer.pkl
```

## Using the Model in Flask

### API Endpoint
The Flask backend now includes: `POST /api/scan-email`

### Request Format
```json
{
  "email": "Your email content here..."
}
```

### Response Format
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

### Frontend Integration
The existing frontend already sends requests to this endpoint:
```javascript
fetch('/api/scan-email', {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({ email: emailContent })
})
```

## Running the Application

### Step 1: Train the Model (First Time Only)
```bash
python train_email_model.py
```

### Step 2: Start Flask Server
```bash
python app.py
```

### Step 3: Open Browser
Navigate to: `http://127.0.0.1:5000`

## Model Details

### Preprocessing
- Converts text to lowercase
- Removes URLs and email addresses
- Removes punctuation
- Removes extra whitespace

### Vectorization
- TfidfVectorizer with:
  - Max features: 5000
  - N-gram range: (1, 2) - unigrams and bigrams
  - Stop words: English
  - Min document frequency: 2
  - Max document frequency: 0.8

### Classification
- Two models trained: Naive Bayes and Logistic Regression
- Best model selected based on accuracy
- Returns prediction with confidence score

### Risk Level Determination
- **High Risk**: Phishing prediction with >80% confidence
- **Medium Risk**: Phishing prediction with 50-80% confidence
- **Low Risk**: Safe prediction

## Improving Model Accuracy

To improve the model:

1. **Add More Data**: Increase dataset size to 1000+ emails
2. **Balance Classes**: Ensure equal phishing and safe emails
3. **Feature Engineering**: Add features like:
   - Email length
   - Number of links
   - Presence of attachments
   - Sender domain analysis
4. **Try Other Models**: Random Forest, SVM, Neural Networks
5. **Hyperparameter Tuning**: Use GridSearchCV

## Troubleshooting

### Error: "Email model not loaded"
- Make sure you ran `train_email_model.py` first
- Check that `email_model.pkl` and `email_vectorizer.pkl` exist in the project root

### Error: "FileNotFoundError: Dataset/email_phishing.csv"
- Ensure the dataset file exists in the Dataset folder
- Check the file name and path

### Low Accuracy
- Add more training data
- Check dataset quality and balance
- Try different preprocessing techniques

## Files Created

After training, you should have:
- `email_model.pkl` - Trained ML model
- `email_vectorizer.pkl` - TF-IDF vectorizer
- `train_email_model.py` - Training script
- `Dataset/email_phishing.csv` - Training dataset

## Notes

- The model is trained locally and runs offline
- No external APIs are used
- Model files should be kept in the project root directory
- Retrain the model when you add more data to the dataset
