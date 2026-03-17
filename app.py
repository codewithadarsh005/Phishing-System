from flask import Flask, render_template, request, jsonify
import pickle
import re
from datetime import datetime
import json
import os
import string

app = Flask(__name__)

# Load existing URL phishing ML model
vector = pickle.load(open("vectorizer.pkl", "rb"))
model = pickle.load(open("phishing.pkl", "rb"))

# Load email phishing ML model
try:
    email_vectorizer = pickle.load(open("email_vectorizer.pkl", "rb"))
    email_model = pickle.load(open("email_model.pkl", "rb"))
    EMAIL_MODEL_LOADED = True
    print("✅ Email phishing model loaded successfully")
except FileNotFoundError:
    EMAIL_MODEL_LOADED = False
    print("⚠️ Email model not found. Please run train_email_model.py first")

# In-memory storage for reports (use database in production)
scan_history = []

# Text preprocessing function for email (same as training)
def preprocess_email_text(text):
    """Clean and preprocess email text"""
    if not text:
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

# Known phishing domains (sample data)
THREAT_DOMAINS = [
    {'domain': 'paypal-secure.com', 'risk': 'High', 'category': 'Financial'},
    {'domain': 'amazon-verify.net', 'risk': 'High', 'category': 'E-commerce'},
    {'domain': 'microsoft-login.org', 'risk': 'High', 'category': 'Tech'},
    {'domain': 'bank-alert.info', 'risk': 'Critical', 'category': 'Financial'},
    {'domain': 'apple-id-verify.com', 'risk': 'High', 'category': 'Tech'},
    {'domain': 'netflix-billing.net', 'risk': 'Medium', 'category': 'Entertainment'},
    {'domain': 'google-security.org', 'risk': 'High', 'category': 'Tech'},
    {'domain': 'fedex-tracking.info', 'risk': 'Medium', 'category': 'Logistics'}
]

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/api/scan-url", methods=['POST'])
def scan_url():
    try:
        data = request.get_json()
        url = data.get('url', '')
        
        if not url:
            return jsonify({'error': 'URL is required'}), 400
        
        # Clean URL
        cleaned_url = re.sub(r'^https?://(www\.)?', '', url)
        
        # Predict using existing model
        prediction = model.predict(vector.transform([cleaned_url]))[0]
        
        # Determine risk level
        if prediction == 'bad':
            result = 'Phishing'
            risk_level = 'High'
            message = 'This URL is identified as a phishing website. Do not proceed!'
        else:
            result = 'Safe'
            risk_level = 'Low'
            message = 'This URL appears to be safe.'
        
        # Save to history
        scan_record = {
            'type': 'URL',
            'content': url,
            'result': result,
            'risk_level': risk_level,
            'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        }
        scan_history.append(scan_record)
        
        return jsonify({
            'success': True,
            'result': result,
            'risk_level': risk_level,
            'message': message,
            'url': url
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route("/api/scan-email", methods=['POST'])
def scan_email():
    try:
        if not EMAIL_MODEL_LOADED:
            return jsonify({
                'error': 'Email model not loaded. Please train the model first by running train_email_model.py'
            }), 500
        
        data = request.get_json()
        email_content = data.get('email', '')
        
        if not email_content:
            return jsonify({'error': 'Email content is required'}), 400
        
        # Preprocess email text
        cleaned_text = preprocess_email_text(email_content)
        
        if not cleaned_text:
            return jsonify({'error': 'Email content is empty after preprocessing'}), 400
        
        # Vectorize the email text
        email_vectorized = email_vectorizer.transform([cleaned_text])
        
        # Predict using ML model
        prediction = email_model.predict(email_vectorized)[0]
        prediction_proba = email_model.predict_proba(email_vectorized)[0]
        
        # Get confidence score
        confidence = max(prediction_proba)
        
        # Determine result and risk level based on prediction
        if prediction == 'phishing' or prediction == 'spam' or prediction == 1:
            result = 'Phishing'
            risk_level = 'High' if confidence > 0.8 else 'Medium'
            message = f'This email is identified as phishing with {confidence:.1%} confidence. Do not click any links!'
        else:
            result = 'Safe'
            risk_level = 'Low'
            message = f'This email appears to be safe with {confidence:.1%} confidence.'
        
        # Count phishing-related keywords for additional context
        phishing_keywords = [
            'urgent', 'verify', 'suspended', 'click here', 'confirm', 'account',
            'password', 'credit card', 'bank', 'prize', 'winner', 'congratulations',
            'act now', 'limited time', 'expire', 'update', 'secure', 'ssn'
        ]
        keywords_found = sum(1 for keyword in phishing_keywords if keyword in email_content.lower())
        
        # Save to history
        scan_record = {
            'type': 'Email',
            'content': email_content[:50] + '...' if len(email_content) > 50 else email_content,
            'result': result,
            'risk_level': risk_level,
            'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        }
        scan_history.append(scan_record)
        
        return jsonify({
            'success': True,
            'result': result,
            'risk_level': risk_level,
            'message': message,
            'keywords_found': keywords_found,
            'confidence': f'{confidence:.1%}'
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route("/api/threats", methods=['GET'])
def get_threats():
    return jsonify({
        'success': True,
        'threats': THREAT_DOMAINS
    })

@app.route("/api/reports", methods=['GET'])
def get_reports():
    # Calculate statistics
    total_scans = len(scan_history)
    phishing_detected = sum(1 for scan in scan_history if scan['result'] in ['Phishing', 'Suspicious'])
    safe_scans = sum(1 for scan in scan_history if scan['result'] == 'Safe')
    
    return jsonify({
        'success': True,
        'stats': {
            'total_scans': total_scans,
            'phishing_detected': phishing_detected,
            'safe_scans': safe_scans
        },
        'recent_scans': scan_history[-10:][::-1]  # Last 10 scans, reversed
    })

if __name__ == "__main__":
    app.run(debug=True)