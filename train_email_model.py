import pandas as pd
import pickle
from sklearn.model_selection import train_test_split
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.naive_bayes import MultinomialNB
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix
import re
import string

# Load dataset
print("Loading email dataset...")
df = pd.read_csv('Dataset/email_phishing.csv')

# Display dataset info
print(f"\nDataset shape: {df.shape}")
print(f"\nColumn names: {df.columns.tolist()}")
print(f"\nFirst few rows:\n{df.head()}")
print(f"\nClass distribution:\n{df['label'].value_counts()}")

# Text preprocessing function
def preprocess_text(text):
    """Clean and preprocess email text"""
    if pd.isna(text):
        return ""
    
    # Convert to lowercase
    text = str(text).lower()
    
    # Remove URLs
    text = re.sub(r'http\S+|www\S+|https\S+', '', text, flags=re.MULTILINE)
    
    # Remove email addresses
    text = re.sub(r'\S+@\S+', '', text)
    
    # Remove punctuation
    text = text.translate(str.maketrans('', '', string.punctuation))
    
    # Remove extra whitespace
    text = ' '.join(text.split())
    
    return text

# Preprocess the text column
print("\nPreprocessing text data...")
df['cleaned_text'] = df['text'].apply(preprocess_text)

# Remove empty rows
df = df[df['cleaned_text'].str.len() > 0]

print(f"Dataset shape after cleaning: {df.shape}")

# Split data
X = df['cleaned_text']
y = df['label']

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y
)

print(f"\nTraining set size: {len(X_train)}")
print(f"Test set size: {len(X_test)}")

# Vectorization
print("\nVectorizing text data...")
vectorizer = TfidfVectorizer(
    max_features=5000,
    min_df=2,
    max_df=0.8,
    ngram_range=(1, 2),
    stop_words='english'
)

X_train_vec = vectorizer.fit_transform(X_train)
X_test_vec = vectorizer.transform(X_test)

print(f"Vocabulary size: {len(vectorizer.vocabulary_)}")

# Train Naive Bayes model
print("\n" + "="*50)
print("Training Multinomial Naive Bayes model...")
print("="*50)

nb_model = MultinomialNB(alpha=0.1)
nb_model.fit(X_train_vec, y_train)

# Predictions
y_pred_nb = nb_model.predict(X_test_vec)

# Evaluation
print(f"\nNaive Bayes Accuracy: {accuracy_score(y_test, y_pred_nb):.4f}")
print("\nClassification Report:")
print(classification_report(y_test, y_pred_nb))
print("\nConfusion Matrix:")
print(confusion_matrix(y_test, y_pred_nb))

# Train Logistic Regression model
print("\n" + "="*50)
print("Training Logistic Regression model...")
print("="*50)

lr_model = LogisticRegression(max_iter=1000, random_state=42)
lr_model.fit(X_train_vec, y_train)

# Predictions
y_pred_lr = lr_model.predict(X_test_vec)

# Evaluation
print(f"\nLogistic Regression Accuracy: {accuracy_score(y_test, y_pred_lr):.4f}")
print("\nClassification Report:")
print(classification_report(y_test, y_pred_lr))
print("\nConfusion Matrix:")
print(confusion_matrix(y_test, y_pred_lr))

# Choose best model (you can modify this based on results)
print("\n" + "="*50)
print("Selecting best model...")
print("="*50)

nb_accuracy = accuracy_score(y_test, y_pred_nb)
lr_accuracy = accuracy_score(y_test, y_pred_lr)

if lr_accuracy > nb_accuracy:
    best_model = lr_model
    model_name = "Logistic Regression"
    print(f"Selected: Logistic Regression (Accuracy: {lr_accuracy:.4f})")
else:
    best_model = nb_model
    model_name = "Naive Bayes"
    print(f"Selected: Naive Bayes (Accuracy: {nb_accuracy:.4f})")

# Save the model and vectorizer
print("\nSaving model and vectorizer...")
with open('email_model.pkl', 'wb') as f:
    pickle.dump(best_model, f)

with open('email_vectorizer.pkl', 'wb') as f:
    pickle.dump(vectorizer, f)

print("\n✅ Model training complete!")
print(f"✅ Saved: email_model.pkl ({model_name})")
print("✅ Saved: email_vectorizer.pkl")

# Test with sample emails
print("\n" + "="*50)
print("Testing with sample emails...")
print("="*50)

sample_emails = [
    "Congratulations! You've won $1,000,000. Click here to claim your prize now!",
    "Hi, this is a reminder about our meeting tomorrow at 3 PM.",
    "URGENT: Your account has been suspended. Verify your identity immediately.",
    "Thanks for your email. I'll get back to you soon."
]

for i, email in enumerate(sample_emails, 1):
    cleaned = preprocess_text(email)
    vectorized = vectorizer.transform([cleaned])
    prediction = best_model.predict(vectorized)[0]
    probability = best_model.predict_proba(vectorized)[0]
    
    print(f"\nSample {i}: {email[:60]}...")
    print(f"Prediction: {prediction}")
    print(f"Confidence: {max(probability):.2%}")
