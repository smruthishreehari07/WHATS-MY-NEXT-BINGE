What's My Next Binge?

A full-stack Machine Learning web application that recommends age-appropriate movies and TV series along with OTT platform availability, built from cleaned Google Forms survey data.


Overview

Choosing what to watch often leads to decision fatigue. What's My Next Binge? addresses this by taking real-world survey responses, cleaning and structuring the unstructured text using Python (pandas), and powering an interactive web interface with three different Machine Learning recommendation strategies: K-Nearest Neighbors (KNN), K-Means Clustering, and a Decision Tree Classifier.


Features

Two Recommendation Modes:
Detailed Search: Filter by age group, preferred genres, languages, content type (Movies, Series, or Both), and choice of ML algorithm.
Quick Recommend: Select only your age group to get 5 instant, age-appropriate recommendations.
Age-Appropriate Filtering: Enforces a strict age hierarchy (under 14, 14-18, 18-30, 30-60, above 60) before generating results.

OTT Platform Badges: Displays where each recommended movie or series is available to stream.
Multi-Algorithm Comparison: Switch between KNN, K-Means, and Decision Tree in the UI to observe how different ML models rank recommendations on the same dataset.


How the Algorithms Work

K-Nearest Neighbors (KNN) — Content Similarity: Encodes the user's selected genres, languages, and content type into a feature vector and computes cosine similarity against all age-appropriate titles to return the top 5 closest matches.
K-Means Clustering — User Persona Grouping: Assigns the user's profile to a learned survey respondent cluster and recommends the most popular age-appropriate titles within that persona group.
Decision Tree Classifier — Preference Classification: Evaluates each candidate title using overlap features (genre_overlap, lang_overlap, type_match, age_match) and ranks titles by predicted probability.


Tech Stack

Backend: Python, Flask, Flask-CORS
Data Cleaning & ML: Pandas, NumPy, Scikit-Learn
Frontend: HTML5, CSS3, Vanilla JavaScript


Project Structure

whats-my-next-binge/
├── app.py                        # Flask server and REST API endpoints
├── data_cleaner.py               # Script to clean and standardize raw survey data
├── recommendation_model.py       # KNN, K-Means, and Decision Tree engine
├── cleaned_content.csv           # Cleaned movie/series catalog with OTT platforms
├── cleaned_user_profiles.csv     # Cleaned survey respondent profiles
├── requirements.txt              # Python dependencies
├── templates/
│   └── index.html                # Main web interface
└── static/
    ├── style.css                 # Styling
    └── script.js                 # Frontend state, API calls, and card rendering

    
Installation & Running Locally

1. Clone the repository
bash
git clone https://github.com/smruthishreehari07/whats-my-next-binge.git
cd whats-my-next-binge
2. Create and activate a virtual environment (recommended)
bash
python -m venv venv
# Windows (PowerShell):
.\venv\Scripts\Activate.ps1
# macOS / Linux:
source venv/bin/activate
3. Install dependencies
bash
pip install -r requirements.txt
4. Run the application
bash
python app.py
5. Open in browser

Visit http://localhost:5000 in your web browser.



API Endpoints

GET / — Serves the web application (index.html).
GET /api/metadata — Returns available genres, languages, and algorithms.
POST /api/recommend — Accepts user preferences as JSON (age_group, genres, languages, preference, algorithm) and returns 5 recommendations.
Data Disclaimer


Recommendations are generated from a custom-collected, localized Google Forms survey dataset rather than a commercial catalog API. As a result, suggestions reflect the viewing preferences of the surveyed sample and are intended to demonstrate how real-world survey data behaves across different ML algorithms.
