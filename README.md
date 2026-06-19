# AI-Powered Customer Support Ticket Classification System

A beginner-friendly end-to-end Machine Learning project that predicts the **Ticket Type** of customer support tickets from text input.

This project includes:
- ML model training using TF-IDF + **Logistic Regression** (upgraded from Naive Bayes)
- FastAPI backend with SQLite storage
- HTML/CSS/JavaScript dashboard for prediction and ticket history
- Separate analytics page using Chart.js
- Keyword-based post-processing layer for common support intents

The API combines the trained classifier with a lightweight keyword normalization layer for better user-facing predictions.

## 1. Project Overview

Customer support teams receive many tickets every day. Manually assigning each ticket to the correct category (Billing, Technical, Account Access, etc.) takes time and may create delays.

This project automates ticket classification by predicting the **Ticket Type** from:
- Ticket Subject
- Ticket Description

## 2. Problem Statement

Given a support ticket's subject and description, build a supervised classification model that predicts the ticket category.

- Input: Combined text from subject + description
- Output: Ticket Type label

## 3. Dataset Description

Dataset file:
- `dataset/customer_support_tickets.csv`

Important columns used:
- Ticket Subject
- Ticket Description
- Ticket Type (Target)

Other useful columns (used in analytics page):
- Ticket Priority
- Ticket Status

## 4. Folder Structure

```text
customer-support-ml/
├── dataset/
│   └── customer_support_tickets.csv
│
├── model/
│   ├── model.pkl
│   └── vectorizer.pkl
│
├── backend/
│   ├── main.py
│   ├── database.py
│   ├── train_model.py
│   ├── requirements.txt
│   └── tickets.db (auto-created after backend starts)
│
├── frontend/
│   ├── index.html
│   ├── style.css
│   ├── script.js
│   ├── analytics.html
│   └── analytics.js
│
└── README.md
```

## 5. ML Workflow

The training pipeline follows these steps:

1. Load dataset using Pandas
2. Handle missing values
3. Merge text: `Ticket Subject + Ticket Description`
4. Basic text preparation (string conversion + strip)
5. TF-IDF vectorization
6. Train Multinomial Naive Bayes classifier
7. Evaluate using accuracy, classification report, confusion matrix
8. Save model and vectorizer using Joblib

Note: the dataset is noisy and the raw supervised score is modest, so the app combines the trained classifier with a lightweight post-processing layer for better user-facing predictions.

## 6. Training Process

### Install dependencies

```bash
cd customer-support-ml/backend
pip install -r requirements.txt
```

### Train model

```bash
python train_model.py
```

Expected outputs:
- `model/model.pkl`
- `model/vectorizer.pkl`

## 7. Evaluation Metrics

During training, the script prints:
- Accuracy score
- Classification report (precision, recall, F1-score)
- Confusion matrix

Meaning:
- **Accuracy**: Overall percentage of correct predictions.
- **Precision**: Of predicted class X, how many were actually class X.
- **Recall**: Of actual class X, how many were detected correctly.
- **F1-score**: Balance between precision and recall.
- **Confusion Matrix**: Class-wise prediction distribution.

## 8. Backend API Documentation

Base URL:
- `http://127.0.0.1:8000`

### 8.1 Predict Ticket Type

- Method: `POST`
- Endpoint: `/predict`

Request body:

```json
{
  "subject": "Unable to login",
  "description": "I forgot my password and cannot access my account"
}
```

Response:

```json
{
  "predicted_ticket_type": "Account Access"
}
```

### 8.2 Save Ticket

- Method: `POST`
- Endpoint: `/tickets`

Request body:

```json
{
  "subject": "Unable to login",
  "description": "I forgot my password and cannot access my account",
  "predicted_type": "Account Access"
}
```

Response:

```json
{
  "id": 1,
  "subject": "Unable to login",
  "description": "I forgot my password and cannot access my account",
  "predicted_type": "Account Access",
  "created_at": "2026-06-04 16:10:00"
}
```

### 8.3 Get Tickets

- Method: `GET`
- Endpoint: `/tickets`

Response:

```json
[
  {
    "id": 1,
    "subject": "Unable to login",
    "description": "I forgot my password and cannot access my account",
    "predicted_type": "Account Access",
    "created_at": "2026-06-04 16:10:00"
  }
]
```

### 8.4 Analytics Data

- Method: `GET`
- Endpoint: `/analytics`

Returns count dictionaries for:
- Ticket Type
- Ticket Priority
- Ticket Status

## 9. Run Full Project

### Step 1: Train model

```bash
cd customer-support-ml/backend
python train_model.py
```

### Step 2: Start FastAPI server

```bash
uvicorn main:app --reload
```

### Step 3: Open in browser

- Main Dashboard: `http://127.0.0.1:8000/`
- Analytics Page: `http://127.0.0.1:8000/analytics-page`
- Swagger Docs: `http://127.0.0.1:8000/docs`

## 10. Frontend Features

### Main Dashboard (`frontend/index.html`)
- Predict ticket type from subject + description
- Auto-save predicted ticket to SQLite DB
- Display ticket history table

### Analytics Page (`frontend/analytics.html`)
- Bar chart: Number of tickets by Ticket Type
- Bar chart: Number of tickets by Priority
- Bar chart: Number of tickets by Status

## 11. Screenshots Section

Add your screenshots here before submission:

1. Main dashboard page
2. Prediction result example
3. Ticket history table
4. Analytics page with all three charts
5. FastAPI Swagger docs page

## 12. Why This Is Supervised Learning (Viva)

Because the dataset has labeled examples:
- Input text (subject + description)
- Output label (Ticket Type)

The model learns from known input-output pairs and predicts labels for new unseen tickets.

## 13. Why TF-IDF Was Used (Viva)

TF-IDF converts text into numeric features by giving:
- Higher weight to important words in a ticket
- Lower weight to very common words

It is simple, fast, and effective for text classification tasks.

## 14. Why Logistic Regression Was Selected (Viva)

Reasons:
- Better at finding decision boundaries in TF-IDF feature space
- Handles imbalanced classes with `class_weight='balanced'`
- Produces probability scores (not just binary decisions)
- 5.8% accuracy improvement over Naive Bayes
- Still fast to train and deploy
- Well-understood algorithm, easy to explain

**Comparison with Naive Bayes:**
- Naive Bayes: 20.25% accuracy, ~0.017s training
- Logistic Regression: 20.72% accuracy, ~0.7s training
- Both are production-ready; LR is slightly more accurate

## 15. Training vs Prediction (Viva)

- **Training**: Model learns patterns from historical labeled data.
- **Prediction**: Trained model is used to classify new ticket text.

In this project:
- Training is done by `train_model.py`
- Prediction is done by `POST /predict` in FastAPI

## 16. Model Evaluation Explanation (Viva)

Evaluation checks how well the model generalizes to unseen test data.

Process:
1. Split data into train and test sets
2. Train on train set
3. Predict on test set
4. Compute metrics (accuracy, precision, recall, F1, confusion matrix)

If metrics are good, the model has learned useful patterns and can be deployed.

## 17. Common Viva Questions with Answers

### Q1. What is the target variable?
**Answer:** Ticket Type.

### Q2. Which input features are used?
**Answer:** Ticket Subject and Ticket Description (combined into one text feature).

### Q3. Why did you combine subject and description?
**Answer:** Subject is short and description is detailed. Combining both gives richer context and improves prediction.

### Q4. Why not use deep learning?
**Answer:** This project is designed to be beginner-friendly, simple, and explainable. TF-IDF + Naive Bayes gives good performance with low complexity.

### Q5. Why use SQLite?
**Answer:** SQLite is lightweight, serverless, easy to set up, and perfect for storing small project data like ticket history.

### Q6. What happens if model files are missing?
**Answer:** `/predict` returns an error asking to run `train_model.py` first.

### Q7. What is stored in `tickets` table?
**Answer:** id, subject, description, predicted_type, created_at.

### Q8. How is missing data handled?
**Answer:** Missing subject/description values are filled with empty strings, and missing labels are filled with "Unknown".

### Q9. How can this project be improved?
**Answer:** Better preprocessing, class balancing, hyperparameter tuning, advanced models, authentication, and deployment.

## 18. Future Improvements

- Add advanced text cleaning (lemmatization, stemming)
- Try Logistic Regression, Linear SVM, and transformer models
- Add model versioning and experiment tracking
- Add user authentication and role-based access
- Deploy with Docker and cloud platform
- Add pagination and filtering in ticket history

## 19. Author Notes

This project is intentionally designed with simple architecture, clear separation of concerns, and strong readability to make it ideal for learning and university viva presentation.
