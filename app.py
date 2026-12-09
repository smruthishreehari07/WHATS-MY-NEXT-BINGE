import os
from flask import Flask, request, jsonify, render_template, send_from_directory
from flask_cors import CORS
from recommendation_model import RecommendationSystem

app = Flask(__name__, template_folder="templates", static_folder="static")
CORS(app)  # Enable Cross-Origin Resource Sharing

# Initialize the recommendation system
recommender = RecommendationSystem()

@app.route("/")
def home():
    """Serves the main landing page of the website."""
    return render_template("index.html")

@app.route("/api/metadata", methods=["GET"])
def get_metadata():
    """Returns available genres and languages for the dropdowns."""
    try:
        return jsonify({
            "genres": recommender.all_genres,
            "languages": recommender.all_languages,
            "algorithms": ["KNN", "K-Means", "Decision Tree"]
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route("/api/recommend", methods=["POST"])
def get_recommendations():
    """Endpoint for generating movie/series recommendations based on user profiles."""
    try:
        data = request.get_json()
        if not data:
            return jsonify({"error": "Missing request payload"}), 400
            
        age_group = data.get("age_group")
        if not age_group:
            return jsonify({"error": "Age group is a required field"}), 400
            
        # Extract optional fields
        genres = data.get("genres", [])
        languages = data.get("languages", [])
        preference = data.get("preference", "Both")
        algorithm = data.get("algorithm", "KNN")
        
        # Call the recommendation model
        recommendations = recommender.recommend(
            age_group=age_group,
            genres=genres,
            languages=languages,
            preference=preference,
            algorithm=algorithm,
            k=5
        )
        
        return jsonify({
            "success": True,
            "age_group": age_group,
            "algorithm_used": algorithm,
            "recommendations": recommendations
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == "__main__":
    # Ensure templates and static directories exist
    os.makedirs("templates", exist_ok=True)
    os.makedirs("static", exist_ok=True)
    
    print("Flask server running at http://localhost:5000")
    app.run(host="0.0.0.0", port=5000, debug=True)
