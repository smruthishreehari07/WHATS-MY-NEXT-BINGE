import numpy as np
import pandas as pd
from sklearn.neighbors import NearestNeighbors
from sklearn.cluster import KMeans
from sklearn.tree import DecisionTreeClassifier

# Define age group hierarchies for filtering
AGE_HIERARCHY = {
    "under 14": ["under 14"],
    "14-18": ["under 14", "14-18"],
    "18-30": ["under 14", "14-18", "18-30"],
    "30-60": ["under 14", "14-18", "18-30", "30-60"],
    "above 60": ["under 14", "14-18", "18-30", "30-60", "above 60"]
}

class RecommendationSystem:
    def __init__(self):
        # Load datasets
        self.df_content = pd.read_csv("cleaned_content.csv")
        self.df_users = pd.read_csv("cleaned_user_profiles.csv")
        
        # Fill missing values
        self.df_content["genres"] = self.df_content["genres"].fillna("Drama")
        self.df_content["languages"] = self.df_content["languages"].fillna("English")
        self.df_content["min_age_group"] = self.df_content["min_age_group"].fillna("under 14")
        self.df_content["ott_platforms"] = self.df_content["ott_platforms"].fillna("YouTube")
        
        # Extract unique metadata categories
        self.all_genres = sorted(list(set([g.strip() for row in self.df_content["genres"] for g in row.split(",") if g.strip()])))
        self.all_languages = sorted(list(set([l.strip() for row in self.df_content["languages"] for l in row.split(",") if l.strip()])))
        self.all_types = ["Movie", "Series"]
        self.all_ages = ["under 14", "14-18", "18-30", "30-60", "above 60"]
        
        # Train ML models
        self._initialize_knn()
        self._initialize_kmeans()
        self._initialize_decision_tree()

    def _get_allowed_age_groups(self, user_age_group):
        """Returns the list of content age ratings a user is allowed to watch."""
        return AGE_HIERARCHY.get(user_age_group, ["under 14"])

    def _encode_profile(self, genres, languages, preference):
        """Encodes user preferences into a binary vector."""
        vec = []
        # Encode genres (multi-hot)
        for g in self.all_genres:
            vec.append(1 if g in genres else 0)
        # Encode languages (multi-hot)
        for l in self.all_languages:
            vec.append(1 if l in languages else 0)
        # Encode content type preference (multi-hot/binary)
        vec.append(1 if preference in ["Movies", "Both"] else 0)
        vec.append(1 if preference in ["Series", "Both"] else 0)
        return np.array(vec)

    def _initialize_knn(self):
        """Builds a KNN model where items are represented by their attributes."""
        # Create item feature matrix
        item_features = []
        for idx, row in self.df_content.iterrows():
            genres = [g.strip() for g in row["genres"].split(",")]
            langs = [l.strip() for l in row["languages"].split(",")]
            pref = "Movies" if row["type"] == "Movie" else "Series"
            vec = self._encode_profile(genres, langs, pref)
            item_features.append(vec)
            
        self.item_feature_matrix = np.array(item_features)
        
        # Fit KNN model (using cosine distance)
        self.knn = NearestNeighbors(n_neighbors=20, metric="cosine", algorithm="brute")
        self.knn.fit(self.item_feature_matrix)

    def _initialize_kmeans(self):
        """Clusters users based on their genre, language, and age group preferences."""
        user_features = []
        for idx, row in self.df_users.iterrows():
            genres = [g.strip() for g in str(row["preferred_genres"]).split(",") if g.strip()]
            langs = [l.strip() for l in str(row["preferred_languages"]).split(",") if l.strip()]
            pref = row["preference"]
            # Encode age group as one-hot
            age_vec = [1 if row["age_group"] == age else 0 for age in self.all_ages]
            pref_vec = list(self._encode_profile(genres, langs, pref))
            user_features.append(age_vec + pref_vec)
            
        self.user_feature_matrix = np.array(user_features)
        
        # Fit KMeans model
        self.kmeans = KMeans(n_clusters=5, random_state=42, n_init=10)
        self.user_clusters = self.kmeans.fit_predict(self.user_feature_matrix)
        self.df_users["cluster"] = self.user_clusters

    def _initialize_decision_tree(self):
        """Trains a Decision Tree to predict user-content compatibility."""
        X = []
        y = []
        
        # Build training set from user histories
        for idx, user_row in self.df_users.iterrows():
            user_genres = set([g.strip() for g in str(user_row["preferred_genres"]).split(",") if g.strip()])
            user_langs = set([l.strip() for l in str(user_row["preferred_languages"]).split(",") if l.strip()])
            user_pref = user_row["preference"]
            liked_content = set([t.strip() for t in str(user_row["liked_content"]).split(",") if t.strip()])
            
            # Positive samples (content user liked)
            pos_count = 0
            for title in liked_content:
                content_rows = self.df_content[self.df_content["title"] == title]
                if content_rows.empty:
                    continue
                content_row = content_rows.iloc[0]
                
                # Extract features
                c_genres = set([g.strip() for g in str(content_row["genres"]).split(",")])
                c_langs = set([l.strip() for l in str(content_row["languages"]).split(",")])
                
                genre_overlap = len(user_genres.intersection(c_genres))
                lang_overlap = len(user_langs.intersection(c_langs))
                type_match = 1 if user_pref == "Both" or (user_pref == "Movies" and content_row["type"] == "Movie") or (user_pref == "Series" and content_row["type"] == "Series") else 0
                age_match = 1 if content_row["min_age_group"] in self._get_allowed_age_groups(user_row["age_group"]) else 0
                
                X.append([genre_overlap, lang_overlap, type_match, age_match])
                y.append(1)
                pos_count += 1
                
            # Negative samples (random content user didn't explicitly watch)
            neg_candidates = self.df_content[~self.df_content["title"].isin(liked_content)]
            if not neg_candidates.empty and pos_count > 0:
                neg_samples = neg_candidates.sample(min(pos_count, len(neg_candidates)), random_state=42)
                for _, content_row in neg_samples.iterrows():
                    c_genres = set([g.strip() for g in str(content_row["genres"]).split(",")])
                    c_langs = set([l.strip() for l in str(content_row["languages"]).split(",")])
                    
                    genre_overlap = len(user_genres.intersection(c_genres))
                    lang_overlap = len(user_langs.intersection(c_langs))
                    type_match = 1 if user_pref == "Both" or (user_pref == "Movies" and content_row["type"] == "Movie") or (user_pref == "Series" and content_row["type"] == "Series") else 0
                    age_match = 1 if content_row["min_age_group"] in self._get_allowed_age_groups(user_row["age_group"]) else 0
                    
                    X.append([genre_overlap, lang_overlap, type_match, age_match])
                    y.append(0)

        X = np.array(X)
        y = np.array(y)
        
        # Fit Decision Tree Classifier
        self.dt_classifier = DecisionTreeClassifier(max_depth=4, random_state=42)
        if len(X) > 0:
            self.dt_classifier.fit(X, y)
        else:
            # Fallback mock model if no data
            self.dt_classifier = None

    def recommend(self, age_group, genres=None, languages=None, preference="Both", algorithm="KNN", k=5):
        """Generates 5 personalized recommendations."""
        allowed_ages = self._get_allowed_age_groups(age_group)
        
        # Filter content by age appropriateness
        filtered_content = self.df_content[self.df_content["min_age_group"].isin(allowed_ages)].copy()
        
        if filtered_content.empty:
            return []

        # OPTION 2: Only age group is provided
        if not genres and not languages:
            # Fallback to popularity: count occurrences of items in user logs
            all_likes = []
            for _, row in self.df_users.iterrows():
                if row["age_group"] == age_group:
                    likes = [t.strip() for t in str(row["liked_content"]).split(",") if t.strip()]
                    all_likes.extend(likes)
            
            from collections import Counter
            counts = Counter(all_likes)
            
            # Add a popularity score column
            filtered_content["pop_score"] = filtered_content["title"].apply(lambda t: counts[t])
            # Sort by popularity, then random
            popular_items = filtered_content.sort_values(by="pop_score", ascending=False).head(k)
            return self._format_output(popular_items, "Popularity-Based filtering (Age Restrict)")

        # OPTION 1: Full filter criteria provided
        # Preprocess query inputs
        query_genres = [g.strip() for g in genres] if isinstance(genres, list) else [g.strip() for g in str(genres).split(",") if g.strip()]
        query_langs = [l.strip() for l in languages] if isinstance(languages, list) else [l.strip() for l in str(languages).split(",") if l.strip()]
        
        # Clean type preference
        if preference not in ["Movies", "Series", "Both"]:
            preference = "Both"

        if algorithm == "KNN":
            # Encode user query
            query_vec = self._encode_profile(query_genres, query_langs, preference).reshape(1, -1)
            
            # Calculate similarity scores (cosine distance) for all content
            similarities = []
            for idx, row in filtered_content.iterrows():
                c_genres = [g.strip() for g in row["genres"].split(",")]
                c_langs = [l.strip() for l in row["languages"].split(",")]
                c_pref = "Movies" if row["type"] == "Movie" else "Series"
                c_vec = self._encode_profile(c_genres, c_langs, c_pref)
                
                # Cosine similarity
                dot_prod = np.dot(query_vec[0], c_vec)
                norms = np.linalg.norm(query_vec[0]) * np.linalg.norm(c_vec)
                sim = dot_prod / norms if norms > 0 else 0
                similarities.append((idx, sim))
            
            # Sort by similarity score descending
            similarities.sort(key=lambda x: x[1], reverse=True)
            top_indices = [x[0] for x in similarities[:k]]
            recommended_df = filtered_content.loc[top_indices]
            return self._format_output(recommended_df, "K-Nearest Neighbors Content Similarity")

        elif algorithm == "K-Means":
            # Find the user cluster
            query_age_vec = [1 if age_group == age else 0 for age in self.all_ages]
            query_pref_vec = list(self._encode_profile(query_genres, query_langs, preference))
            query_user_vec = np.array(query_age_vec + query_pref_vec).reshape(1, -1)
            
            cluster = self.kmeans.predict(query_user_vec)[0]
            cluster_users = self.df_users[self.df_users["cluster"] == cluster]
            
            # Find most popular items in this cluster
            cluster_likes = []
            for _, u_row in cluster_users.iterrows():
                likes = [t.strip() for t in str(u_row["liked_content"]).split(",") if t.strip()]
                cluster_likes.extend(likes)
            
            from collections import Counter
            counts = Counter(cluster_likes)
            
            filtered_content["cluster_score"] = filtered_content["title"].apply(lambda t: counts[t])
            # Recommend items matching type preference
            if preference == "Movies":
                type_filtered = filtered_content[filtered_content["type"] == "Movie"]
            elif preference == "Series":
                type_filtered = filtered_content[filtered_content["type"] == "Series"]
            else:
                type_filtered = filtered_content
                
            if type_filtered.empty:
                type_filtered = filtered_content
                
            recommended_df = type_filtered.sort_values(by="cluster_score", ascending=False).head(k)
            return self._format_output(recommended_df, f"K-Means User Persona Clustering (Cluster {cluster})")

        elif algorithm == "Decision Tree":
            # Predict scores for each content item
            predictions = []
            q_genres_set = set(query_genres)
            q_langs_set = set(query_langs)
            
            for idx, row in filtered_content.iterrows():
                c_genres = set([g.strip() for g in row["genres"].split(",")])
                c_langs = set([l.strip() for l in row["languages"].split(",")])
                
                genre_overlap = len(q_genres_set.intersection(c_genres))
                lang_overlap = len(q_langs_set.intersection(c_langs))
                type_match = 1 if preference == "Both" or (preference == "Movies" and row["type"] == "Movie") or (preference == "Series" and row["type"] == "Series") else 0
                age_match = 1 # Already age-filtered
                
                feat = np.array([[genre_overlap, lang_overlap, type_match, age_match]])
                if self.dt_classifier is not None:
                    prob = self.dt_classifier.predict_proba(feat)[0][1] # Probability of "liking"
                else:
                    prob = (genre_overlap + lang_overlap + type_match) / 5.0 # Fallback heuristic
                    
                predictions.append((idx, prob))
                
            # Sort by probability
            predictions.sort(key=lambda x: x[1], reverse=True)
            top_indices = [x[0] for x in predictions[:k]]
            recommended_df = filtered_content.loc[top_indices]
            return self._format_output(recommended_df, "Decision Tree Preference Classification")
            
        else:
            # Fallback
            return self._format_output(filtered_content.sample(min(k, len(filtered_content))), "Random Filter")

    def _format_output(self, df, reason):
        """Formats the pandas DataFrame records into a list of dictionaries."""
        results = []
        for idx, row in df.iterrows():
            results.append({
                "title": row["title"],
                "type": row["type"],
                "genres": [g.strip() for g in row["genres"].split(",")],
                "languages": [l.strip() for l in row["languages"].split(",")],
                "min_age_group": row["min_age_group"],
                "ott_platforms": [o.strip() for o in row["ott_platforms"].split(",")],
                "recommendation_engine": reason
            })
        return results

# Self-test code
if __name__ == "__main__":
    recommender = RecommendationSystem()
    print("Testing recommendation model...")
    print("\n--- KNN Recommendation ---")
    knn_res = recommender.recommend("18-30", ["Action", "Sci-Fi"], ["English"], "Both", "KNN")
    for r in knn_res:
        print(f"- {r['title']} ({r['type']}) | OTT: {r['ott_platforms']} | Engine: {r['recommendation_engine']}")
        
    print("\n--- KMeans Recommendation ---")
    kmeans_res = recommender.recommend("18-30", ["Comedy", "Romance"], ["English", "Hindi"], "Both", "K-Means")
    for r in kmeans_res:
        print(f"- {r['title']} ({r['type']}) | OTT: {r['ott_platforms']} | Engine: {r['recommendation_engine']}")

    print("\n--- Decision Tree Recommendation ---")
    dt_res = recommender.recommend("under 14", ["Animation", "Family"], ["English"], "Movies", "Decision Tree")
    for r in dt_res:
        print(f"- {r['title']} ({r['type']}) | OTT: {r['ott_platforms']} | Engine: {r['recommendation_engine']}")

    print("\n--- Option 2 (Age Only) ---")
    age_res = recommender.recommend("under 14")
    for r in age_res:
         print(f"- {r['title']} ({r['type']}) | OTT: {r['ott_platforms']} | Engine: {r['recommendation_engine']}")
