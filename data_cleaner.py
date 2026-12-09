import os
import re
import pandas as pd

def clean_genre(genre_str):
    if not isinstance(genre_str, str):
        return []
    # split by comma, strip whitespace, titlecase
    genres = [g.strip().title() for g in genre_str.split(',') if g.strip()]
    return list(set(genres))

def clean_language(lang_str):
    if not isinstance(lang_str, str):
        return []
    langs = [l.strip().title() for l in lang_str.split(',') if l.strip()]
    return list(set(langs))

def clean_preference(pref_str):
    if not isinstance(pref_str, str):
        return "Both"
    pref = pref_str.lower()
    if "both" in pref:
        return "Both"
    elif "series" in pref:
        return "Series"
    elif "movies" in pref or "movie" in pref:
        return "Movies"
    return "Both"

# Mapping of raw, lowercase, stripped search keys to canonical titles, attributes, and OTT platforms.
# For sequels/franchises like Harry Potter, we will expand them into lists of items during mapping.
CONTENT_DATABASE = {
    "dhurandhar": [
        {"title": "Dhurandhar", "type": "Movie", "genres": ["Action", "Thriller"], "languages": ["Hindi"], "min_age_group": "14-18", "ott_platforms": ["Netflix"]},
        {"title": "Dhurandhar: The Revenge", "type": "Movie", "genres": ["Action", "Thriller"], "languages": ["Hindi"], "min_age_group": "14-18", "ott_platforms": ["JioCinema"]}
    ],
    "friends": [
        {"title": "Friends", "type": "Series", "genres": ["Comedy", "Romance"], "languages": ["English"], "min_age_group": "14-18", "ott_platforms": ["Netflix", "Max"]}
    ],
    "kantara": [
        {"title": "Kantara", "type": "Movie", "genres": ["Action", "Thriller", "Drama"], "languages": ["Kannada", "Hindi", "Telugu", "Tamil", "Malayalam"], "min_age_group": "14-18", "ott_platforms": ["Netflix", "Prime Video"]},
        {"title": "Kantara: A Legend Chapter 1", "type": "Movie", "genres": ["Action", "Thriller", "Drama"], "languages": ["Kannada", "Hindi", "Telugu", "Tamil", "Malayalam"], "min_age_group": "14-18", "ott_platforms": ["Prime Video"]}
    ],
    "kantara 1": [
        {"title": "Kantara", "type": "Movie", "genres": ["Action", "Thriller", "Drama"], "languages": ["Kannada", "Hindi", "Telugu", "Tamil", "Malayalam"], "min_age_group": "14-18", "ott_platforms": ["Netflix", "Prime Video"]}
    ],
    "kantara 2": [
        {"title": "Kantara: A Legend Chapter 1", "type": "Movie", "genres": ["Action", "Thriller", "Drama"], "languages": ["Kannada", "Hindi", "Telugu", "Tamil", "Malayalam"], "min_age_group": "14-18", "ott_platforms": ["Prime Video"]}
    ],
    "modern family": [
        {"title": "Modern Family", "type": "Series", "genres": ["Comedy", "Romance", "Drama"], "languages": ["English"], "min_age_group": "14-18", "ott_platforms": ["Disney+ Hotstar"]}
    ],
    "3 idiots": [
        {"title": "3 Idiots", "type": "Movie", "genres": ["Comedy", "Drama"], "languages": ["Hindi"], "min_age_group": "under 14", "ott_platforms": ["Netflix", "Prime Video"]}
    ],
    "3idiots": [
        {"title": "3 Idiots", "type": "Movie", "genres": ["Comedy", "Drama"], "languages": ["Hindi"], "min_age_group": "under 14", "ott_platforms": ["Netflix", "Prime Video"]}
    ],
    "harry potter": [
        {"title": f"Harry Potter and the {part}", "type": "Movie", "genres": ["Fantasy", "Adventure", "Family"], "languages": ["English", "Hindi", "Tamil", "Telugu"], "min_age_group": "under 14", "ott_platforms": ["JioCinema"]}
        for part in [
            "Sorcerer's Stone", "Chamber of Secrets", "Prisoner of Azkaban", 
            "Goblet of Fire", "Order of the Phoenix", "Half-Blood Prince", 
            "Deathly Hallows - Part 1", "Deathly Hallows - Part 2"
        ]
    ],
    "harry potter movies": [
        {"title": f"Harry Potter and the {part}", "type": "Movie", "genres": ["Fantasy", "Adventure", "Family"], "languages": ["English", "Hindi", "Tamil", "Telugu"], "min_age_group": "under 14", "ott_platforms": ["JioCinema"]}
        for part in [
            "Sorcerer's Stone", "Chamber of Secrets", "Prisoner of Azkaban", 
            "Goblet of Fire", "Order of the Phoenix", "Half-Blood Prince", 
            "Deathly Hallows - Part 1", "Deathly Hallows - Part 2"
        ]
    ],
    "harry potter and the prisoner of askaban": [
        {"title": "Harry Potter and the Prisoner of Azkaban", "type": "Movie", "genres": ["Fantasy", "Adventure", "Family"], "languages": ["English", "Hindi"], "min_age_group": "under 14", "ott_platforms": ["JioCinema"]}
    ],
    "panchayat": [
        {"title": "Panchayat", "type": "Series", "genres": ["Comedy", "Drama"], "languages": ["Hindi"], "min_age_group": "under 14", "ott_platforms": ["Prime Video"]}
    ],
    "all of us are dead": [
        {"title": "All of Us Are Dead", "type": "Series", "genres": ["Horror", "Thriller", "Action"], "languages": ["Korean", "English"], "min_age_group": "18-30", "ott_platforms": ["Netflix"]}
    ],
    "family reunion": [
        {"title": "Family Reunion", "type": "Series", "genres": ["Comedy", "Family"], "languages": ["English"], "min_age_group": "under 14", "ott_platforms": ["Netflix"]}
    ],
    "if wishes could kill": [
        {"title": "If Wishes Could Kill", "type": "Series", "genres": ["Horror", "Mystery", "Thriller"], "languages": ["Korean", "English"], "min_age_group": "14-18", "ott_platforms": ["Netflix"]}
    ],
    "just add magic": [
        {"title": "Just Add Magic", "type": "Series", "genres": ["Fantasy", "Adventure", "Comedy"], "languages": ["English"], "min_age_group": "under 14", "ott_platforms": ["Prime Video"]}
    ],
    "interstellar": [
        {"title": "Interstellar", "type": "Movie", "genres": ["Sci-Fi", "Adventure", "Drama"], "languages": ["English", "Hindi"], "min_age_group": "14-18", "ott_platforms": ["Prime Video", "Netflix"]}
    ],
    "young sheldon": [
        {"title": "Young Sheldon", "type": "Series", "genres": ["Comedy", "Family"], "languages": ["English"], "min_age_group": "under 14", "ott_platforms": ["Netflix", "Prime Video"]}
    ],
    "taare zameen par": [
        {"title": "Taare Zameen Par", "type": "Movie", "genres": ["Drama", "Family"], "languages": ["Hindi"], "min_age_group": "under 14", "ott_platforms": ["Netflix"]}
    ],
    "tare zamen pe": [
        {"title": "Taare Zameen Par", "type": "Movie", "genres": ["Drama", "Family"], "languages": ["Hindi"], "min_age_group": "under 14", "ott_platforms": ["Netflix"]}
    ],
    "sitaree zameen par": [
        {"title": "Sitaree Zameen Par", "type": "Movie", "genres": ["Drama", "Comedy"], "languages": ["Hindi"], "min_age_group": "under 14", "ott_platforms": ["Netflix"]}
    ],
    "tmkoc": [
        {"title": "Taarak Mehta Ka Ooltah Chashmah", "type": "Series", "genres": ["Comedy", "Family"], "languages": ["Hindi"], "min_age_group": "under 14", "ott_platforms": ["SonyLIV", "YouTube"]}
    ],
    "the intern": [
        {"title": "The Intern", "type": "Movie", "genres": ["Comedy", "Drama"], "languages": ["English"], "min_age_group": "14-18", "ott_platforms": ["Netflix", "Prime Video"]}
    ],
    "su from so": [
        {"title": "Su From So", "type": "Movie", "genres": ["Horror", "Comedy"], "languages": ["Kannada"], "min_age_group": "14-18", "ott_platforms": ["JioCinema"]}
    ],
    "the nun": [
        {"title": "The Nun", "type": "Movie", "genres": ["Horror", "Mystery", "Thriller"], "languages": ["English"], "min_age_group": "18-30", "ott_platforms": ["Netflix", "Max"]}
    ],
    "dasvi": [
        {"title": "Dasvi", "type": "Movie", "genres": ["Comedy", "Drama"], "languages": ["Hindi"], "min_age_group": "14-18", "ott_platforms": ["Netflix", "JioCinema"]}
    ],
    "goolmaal again": [
        {"title": "Golmaal Again", "type": "Movie", "genres": ["Comedy", "Horror", "Action"], "languages": ["Hindi"], "min_age_group": "under 14", "ott_platforms": ["Disney+ Hotstar", "Prime Video"]}
    ],
    "to all the boys i loved before": [
        {"title": "To All the Boys I've Loved Before", "type": "Movie", "genres": ["Romance", "Drama", "Comedy"], "languages": ["English"], "min_age_group": "14-18", "ott_platforms": ["Netflix"]}
    ],
    "12th fail": [
        {"title": "12th Fail", "type": "Movie", "genres": ["Drama", "Biography"], "languages": ["Hindi", "Kannada", "Tamil", "Telugu"], "min_age_group": "under 14", "ott_platforms": ["Disney+ Hotstar"]}
    ],
    "dangal": [
        {"title": "Dangal", "type": "Movie", "genres": ["Drama", "Biography", "Sport"], "languages": ["Hindi"], "min_age_group": "under 14", "ott_platforms": ["Netflix"]}
    ],
    "dungal": [
        {"title": "Dangal", "type": "Movie", "genres": ["Drama", "Biography", "Sport"], "languages": ["Hindi"], "min_age_group": "under 14", "ott_platforms": ["Netflix"]}
    ],
    "83": [
        {"title": "83", "type": "Movie", "genres": ["Drama", "Biography", "Sport"], "languages": ["Hindi", "Kannada", "Tamil", "Telugu", "Malayalam"], "min_age_group": "under 14", "ott_platforms": ["Netflix", "Disney+ Hotstar"]}
    ],
    "hello": [
        {"title": "Hello!", "type": "Movie", "genres": ["Romance", "Action", "Drama"], "languages": ["Telugu"], "min_age_group": "14-18", "ott_platforms": ["Disney+ Hotstar"]}
    ],
    "one piece": [
        {"title": "One Piece", "type": "Series", "genres": ["Anime", "Action", "Adventure", "Fantasy"], "languages": ["Japanese", "English"], "min_age_group": "14-18", "ott_platforms": ["Netflix", "Crunchyroll"]}
    ],
    "family man": [
        {"title": "The Family Man", "type": "Series", "genres": ["Action", "Thriller", "Drama", "Comedy"], "languages": ["Hindi"], "min_age_group": "18-30", "ott_platforms": ["Prime Video"]}
    ],
    "the family man": [
        {"title": "The Family Man", "type": "Series", "genres": ["Action", "Thriller", "Drama", "Comedy"], "languages": ["Hindi"], "min_age_group": "18-30", "ott_platforms": ["Prime Video"]}
    ],
    "article 370": [
        {"title": "Article 370", "type": "Movie", "genres": ["Action", "Thriller", "Drama"], "languages": ["Hindi"], "min_age_group": "14-18", "ott_platforms": ["Netflix"]}
    ],
    "happy new year": [
        {"title": "Happy New Year", "type": "Movie", "genres": ["Action", "Comedy", "Thriller"], "languages": ["Hindi"], "min_age_group": "under 14", "ott_platforms": ["Netflix"]}
    ],
    "sinchan": [
        {"title": "Shin-chan", "type": "Series", "genres": ["Anime", "Comedy", "Kids"], "languages": ["Japanese", "Hindi", "English"], "min_age_group": "under 14", "ott_platforms": ["Disney+ Hotstar", "YouTube"]}
    ],
    "doremon": [
        {"title": "Doraemon", "type": "Series", "genres": ["Anime", "Comedy", "Sci-Fi", "Kids"], "languages": ["Japanese", "Hindi", "English"], "min_age_group": "under 14", "ott_platforms": ["Disney+ Hotstar", "YouTube"]}
    ],
    "dairy of a wimpy kid": [
        {"title": "Diary of a Wimpy Kid", "type": "Movie", "genres": ["Comedy", "Family"], "languages": ["English"], "min_age_group": "under 14", "ott_platforms": ["Disney+"]}
    ],
    "haikyuu": [
        {"title": "Haikyu!!", "type": "Series", "genres": ["Anime", "Comedy", "Sport"], "languages": ["Japanese", "English"], "min_age_group": "under 14", "ott_platforms": ["Netflix", "Crunchyroll"]}
    ],
    "haikyu": [
        {"title": "Haikyu!!", "type": "Series", "genres": ["Anime", "Comedy", "Sport"], "languages": ["Japanese", "English"], "min_age_group": "under 14", "ott_platforms": ["Netflix", "Crunchyroll"]}
    ],
    "barfi": [
        {"title": "Barfi!", "type": "Movie", "genres": ["Romance", "Drama", "Comedy"], "languages": ["Hindi"], "min_age_group": "under 14", "ott_platforms": ["Netflix"]}
    ],
    "rajakumara": [
        {"title": "Raajakumara", "type": "Movie", "genres": ["Drama", "Action", "Comedy"], "languages": ["Kannada"], "min_age_group": "under 14", "ott_platforms": ["Prime Video"]}
    ],
    "suits": [
        {"title": "Suits", "type": "Series", "genres": ["Drama", "Comedy"], "languages": ["English"], "min_age_group": "14-18", "ott_platforms": ["Netflix", "Peacock"]}
    ],
    "the middle": [
        {"title": "The Middle", "type": "Series", "genres": ["Comedy", "Family"], "languages": ["English"], "min_age_group": "under 14", "ott_platforms": ["Prime Video"]}
    ],
    "bleach": [
        {"title": "Bleach", "type": "Series", "genres": ["Anime", "Action", "Fantasy"], "languages": ["Japanese", "English"], "min_age_group": "14-18", "ott_platforms": ["Disney+ Hotstar", "Hulu"]}
    ],
    "rrr": [
        {"title": "RRR", "type": "Movie", "genres": ["Action", "Drama", "Historical"], "languages": ["Telugu", "Hindi", "Tamil", "Kannada", "Malayalam"], "min_age_group": "14-18", "ott_platforms": ["Netflix", "ZEE5", "Disney+ Hotstar"]}
    ],
    "bahubali": [
        {"title": "Baahubali: The Beginning", "type": "Movie", "genres": ["Action", "Drama", "Fantasy"], "languages": ["Telugu", "Hindi", "Tamil", "Kannada", "Malayalam"], "min_age_group": "14-18", "ott_platforms": ["Disney+ Hotstar", "Netflix"]},
        {"title": "Baahubali 2: The Conclusion", "type": "Movie", "genres": ["Action", "Drama", "Fantasy"], "languages": ["Telugu", "Hindi", "Tamil", "Kannada", "Malayalam"], "min_age_group": "14-18", "ott_platforms": ["Disney+ Hotstar", "Netflix"]}
    ],
    "baubhali": [
        {"title": "Baahubali: The Beginning", "type": "Movie", "genres": ["Action", "Drama", "Fantasy"], "languages": ["Telugu", "Hindi", "Tamil", "Kannada", "Malayalam"], "min_age_group": "14-18", "ott_platforms": ["Disney+ Hotstar", "Netflix"]},
        {"title": "Baahubali 2: The Conclusion", "type": "Movie", "genres": ["Action", "Drama", "Fantasy"], "languages": ["Telugu", "Hindi", "Tamil", "Kannada", "Malayalam"], "min_age_group": "14-18", "ott_platforms": ["Disney+ Hotstar", "Netflix"]}
    ],
    "k pop deman hunters": [
        {"title": "K-Pop: Demon Hunters", "type": "Movie", "genres": ["Anime", "Action", "Fantasy"], "languages": ["English"], "min_age_group": "under 14", "ott_platforms": ["Netflix"]}
    ],
    "lokah chapter 1: chandra": [
        {"title": "Lokah Chapter 1: Chandra", "type": "Movie", "genres": ["Action", "Fantasy", "Superhero"], "languages": ["Malayalam"], "min_age_group": "14-18", "ott_platforms": ["Disney+ Hotstar"]}
    ],
    "the devil wears prada": [
        {"title": "The Devil Wears Prada", "type": "Movie", "genres": ["Comedy", "Drama", "Romance"], "languages": ["English"], "min_age_group": "14-18", "ott_platforms": ["Disney+ Hotstar"]}
    ],
    "the summer i turned pretty": [
        {"title": "The Summer I Turned Pretty", "type": "Series", "genres": ["Romance", "Drama"], "languages": ["English"], "min_age_group": "14-18", "ott_platforms": ["Prime Video"]}
    ],
    "xo kitty": [
        {"title": "XO, Kitty", "type": "Series", "genres": ["Romance", "Comedy", "Drama"], "languages": ["English"], "min_age_group": "14-18", "ott_platforms": ["Netflix"]}
    ],
    "lion": [
        {"title": "Lion", "type": "Movie", "genres": ["Drama", "Biography"], "languages": ["English"], "min_age_group": "14-18", "ott_platforms": ["Netflix", "Prime Video"]}
    ],
    "ms dhoni": [
        {"title": "M.S. Dhoni: The Untold Story", "type": "Movie", "genres": ["Drama", "Biography", "Sport"], "languages": ["Hindi", "Tamil", "Telugu"], "min_age_group": "under 14", "ott_platforms": ["Disney+ Hotstar"]}
    ],
    "chillar party": [
        {"title": "Chillar Party", "type": "Movie", "genres": ["Comedy", "Family", "Drama"], "languages": ["Hindi"], "min_age_group": "under 14", "ott_platforms": ["Netflix"]}
    ],
    "the residence": [
        {"title": "The Residence", "type": "Series", "genres": ["Mystery", "Drama"], "languages": ["English"], "min_age_group": "14-18", "ott_platforms": ["Netflix"]}
    ],
    "zootopia 2": [
        {"title": "Zootopia 2", "type": "Movie", "genres": ["Animation", "Comedy", "Adventure", "Family"], "languages": ["English"], "min_age_group": "under 14", "ott_platforms": ["Disney+"]}
    ],
    "inside out 2": [
        {"title": "Inside Out 2", "type": "Movie", "genres": ["Animation", "Comedy", "Family", "Drama"], "languages": ["English"], "min_age_group": "under 14", "ott_platforms": ["Disney+"]}
    ],
    "hridayam": [
        {"title": "Hridayam", "type": "Movie", "genres": ["Drama", "Romance", "Musical"], "languages": ["Malayalam"], "min_age_group": "under 14", "ott_platforms": ["Disney+ Hotstar"]}
    ],
    "when life gives you tangerines": [
        {"title": "When Life Gives You Tangerines", "type": "Series", "genres": ["Drama", "Romance"], "languages": ["Korean"], "min_age_group": "14-18", "ott_platforms": ["Netflix"]}
    ],
    "anne with an e": [
        {"title": "Anne with an E", "type": "Series", "genres": ["Drama", "Family"], "languages": ["English"], "min_age_group": "14-18", "ott_platforms": ["Netflix"]}
    ],
    "breaking bad": [
        {"title": "Breaking Bad", "type": "Series", "genres": ["Crime", "Drama", "Thriller"], "languages": ["English"], "min_age_group": "18-30", "ott_platforms": ["Netflix"]}
    ],
    "banglore days": [
        {"title": "Bangalore Days", "type": "Movie", "genres": ["Comedy", "Drama", "Romance"], "languages": ["Malayalam"], "min_age_group": "14-18", "ott_platforms": ["Disney+ Hotstar", "Prime Video"]}
    ],
    "bangalore days": [
        {"title": "Bangalore Days", "type": "Movie", "genres": ["Comedy", "Drama", "Romance"], "languages": ["Malayalam"], "min_age_group": "14-18", "ott_platforms": ["Disney+ Hotstar", "Prime Video"]}
    ],
    "weapons": [
        {"title": "Weapons", "type": "Movie", "genres": ["Thriller", "Horror"], "languages": ["English"], "min_age_group": "18-30", "ott_platforms": ["Netflix"]}
    ],
    "adolescence": [
        {"title": "Adolescence", "type": "Series", "genres": ["Drama", "Romance"], "languages": ["English"], "min_age_group": "14-18", "ott_platforms": ["Netflix"]}
    ],
    "cutputlli": [
        {"title": "Cuttputlli", "type": "Movie", "genres": ["Thriller", "Crime"], "languages": ["Hindi"], "min_age_group": "18-30", "ott_platforms": ["Disney+ Hotstar"]}
    ],
    "cuttputlli": [
        {"title": "Cuttputlli", "type": "Movie", "genres": ["Thriller", "Crime"], "languages": ["Hindi"], "min_age_group": "18-30", "ott_platforms": ["Disney+ Hotstar"]}
    ],
    "made in korea": [
        {"title": "Made in Korea", "type": "Series", "genres": ["Crime", "Drama", "Thriller"], "languages": ["Korean"], "min_age_group": "18-30", "ott_platforms": ["Netflix"]}
    ],
    "tourist family": [
        {"title": "Tourist Family", "type": "Movie", "genres": ["Drama", "Family"], "languages": ["Tamil"], "min_age_group": "under 14", "ott_platforms": ["Prime Video"]}
    ],
    "idly khadaai": [
        {"title": "Idli Kadai", "type": "Movie", "genres": ["Drama", "Comedy"], "languages": ["Tamil"], "min_age_group": "under 14", "ott_platforms": ["Prime Video"]}
    ],
    "idli kadai": [
        {"title": "Idli Kadai", "type": "Movie", "genres": ["Drama", "Comedy"], "languages": ["Tamil"], "min_age_group": "under 14", "ott_platforms": ["Prime Video"]}
    ],
    "second case of seetharaam": [
        {"title": "Second Case of Seetharam", "type": "Movie", "genres": ["Crime", "Thriller"], "languages": ["Kannada"], "min_age_group": "14-18", "ott_platforms": ["JioCinema"]}
    ],
    "vincenzo": [
        {"title": "Vincenzo", "type": "Series", "genres": ["Comedy", "Crime", "Drama"], "languages": ["Korean", "English"], "min_age_group": "18-30", "ott_platforms": ["Netflix"]}
    ],
    "rajma chawaal": [
        {"title": "Rajma Chawal", "type": "Movie", "genres": ["Comedy", "Drama"], "languages": ["Hindi"], "min_age_group": "14-18", "ott_platforms": ["Netflix"]}
    ],
    "mahraaja": [
        {"title": "Maharaja", "type": "Movie", "genres": ["Action", "Thriller", "Drama"], "languages": ["Tamil", "Hindi", "Telugu", "Kannada", "Malayalam"], "min_age_group": "18-30", "ott_platforms": ["Netflix"]}
    ],
    "maharaja": [
        {"title": "Maharaja", "type": "Movie", "genres": ["Action", "Thriller", "Drama"], "languages": ["Tamil", "Hindi", "Telugu", "Kannada", "Malayalam"], "min_age_group": "18-30", "ott_platforms": ["Netflix"]}
    ],
    "bulbull": [
        {"title": "Bulbbul", "type": "Movie", "genres": ["Horror", "Mystery", "Drama"], "languages": ["Hindi"], "min_age_group": "18-30", "ott_platforms": ["Netflix"]}
    ],
    "mrs. chatterjee vs norway": [
        {"title": "Mrs. Chatterjee Vs Norway", "type": "Movie", "genres": ["Drama", "Biography"], "languages": ["Hindi", "English"], "min_age_group": "under 14", "ott_platforms": ["Netflix"]}
    ],
    "article 15": [
        {"title": "Article 15", "type": "Movie", "genres": ["Crime", "Drama", "Thriller"], "languages": ["Hindi"], "min_age_group": "18-30", "ott_platforms": ["Netflix", "Prime Video"]}
    ],
    "bhoot part one: the haunted ship": [
        {"title": "Bhoot: Part One - The Haunted Ship", "type": "Movie", "genres": ["Horror", "Mystery"], "languages": ["Hindi"], "min_age_group": "18-30", "ott_platforms": ["Prime Video"]}
    ],
    "shaitaan": [
        {"title": "Shaitaan", "type": "Movie", "genres": ["Horror", "Thriller"], "languages": ["Hindi"], "min_age_group": "18-30", "ott_platforms": ["Netflix"]}
    ],
    "amaraan": [
        {"title": "Amaran", "type": "Movie", "genres": ["Biography", "Action", "Drama"], "languages": ["Tamil", "Hindi", "Telugu", "Kannada", "Malayalam"], "min_age_group": "14-18", "ott_platforms": ["Netflix"]}
    ],
    "munjya": [
        {"title": "Munjya", "type": "Movie", "genres": ["Comedy", "Horror"], "languages": ["Hindi"], "min_age_group": "14-18", "ott_platforms": ["Disney+ Hotstar"]}
    ],
    "baby": [
        {"title": "Baby", "type": "Movie", "genres": ["Romance", "Drama"], "languages": ["Telugu"], "min_age_group": "18-30", "ott_platforms": ["Aha"]}
    ],
    "a thursday": [
        {"title": "A Thursday", "type": "Movie", "genres": ["Thriller", "Drama"], "languages": ["Hindi"], "min_age_group": "18-30", "ott_platforms": ["Disney+ Hotstar"]}
    ],
    "asur": [
        {"title": "Asur", "type": "Series", "genres": ["Thriller", "Crime", "Mystery"], "languages": ["Hindi"], "min_age_group": "18-30", "ott_platforms": ["JioCinema"]}
    ],
    "bandish bandits": [
        {"title": "Bandish Bandits", "type": "Series", "genres": ["Romance", "Drama", "Musical"], "languages": ["Hindi"], "min_age_group": "14-18", "ott_platforms": ["Prime Video"]}
    ],
    "walking dead": [
        {"title": "The Walking Dead", "type": "Series", "genres": ["Horror", "Drama", "Thriller"], "languages": ["English"], "min_age_group": "18-30", "ott_platforms": ["Netflix"]}
    ],
    "mungaru male": [
        {"title": "Mungaru Male", "type": "Movie", "genres": ["Romance", "Drama"], "languages": ["Kannada"], "min_age_group": "under 14", "ott_platforms": ["Prime Video"]}
    ],
    "supernatural": [
        {"title": "Supernatural", "type": "Series", "genres": ["Horror", "Fantasy", "Drama"], "languages": ["English"], "min_age_group": "14-18", "ott_platforms": ["Prime Video"]}
    ],
    "love mocktail 3": [
        {"title": "Love Mocktail", "type": "Movie", "genres": ["Romance", "Comedy"], "languages": ["Kannada"], "min_age_group": "14-18", "ott_platforms": ["Prime Video"]}
    ],
    "zindagi na milegi dobara": [
        {"title": "Zindagi Na Milegi Dobara", "type": "Movie", "genres": ["Comedy", "Drama", "Adventure"], "languages": ["Hindi"], "min_age_group": "14-18", "ott_platforms": ["Netflix", "Prime Video"]}
    ],
    "sharade": [
        {"title": "Sharade", "type": "Series", "genres": ["Drama"], "languages": ["Kannada"], "min_age_group": "under 14", "ott_platforms": ["Disney+ Hotstar"]}
    ],
    "aase": [
        {"title": "Aase", "type": "Series", "genres": ["Drama"], "languages": ["Kannada"], "min_age_group": "under 14", "ott_platforms": ["Disney+ Hotstar"]}
    ],
    "super nani": [
        {"title": "Super Nani", "type": "Movie", "genres": ["Drama", "Comedy"], "languages": ["Hindi"], "min_age_group": "under 14", "ott_platforms": ["Prime Video", "YouTube"]}
    ],
    "gortimer gibbons life on normal street": [
        {"title": "Gortimer Gibbon's Life on Normal Street", "type": "Series", "genres": ["Family", "Adventure"], "languages": ["English"], "min_age_group": "under 14", "ott_platforms": ["Prime Video"]}
    ],
    "masha and the bear": [
        {"title": "Masha and the Bear", "type": "Series", "genres": ["Kids", "Animation", "Comedy"], "languages": ["English", "Russian"], "min_age_group": "under 14", "ott_platforms": ["Netflix"]}
    ],
    "sofia the first": [
        {"title": "Sofia the First", "type": "Series", "genres": ["Kids", "Animation", "Fantasy"], "languages": ["English"], "min_age_group": "under 14", "ott_platforms": ["Disney+ Hotstar"]}
    ],
    "the parent trap": [
        {"title": "The Parent Trap", "type": "Movie", "genres": ["Comedy", "Family", "Romance"], "languages": ["English"], "min_age_group": "under 14", "ott_platforms": ["Disney+ Hotstar"]}
    ],
    "big red": [
        {"title": "Big Red", "type": "Movie", "genres": ["Family", "Adventure"], "languages": ["English"], "min_age_group": "under 14", "ott_platforms": ["Disney+"]}
    ],
    "toy story": [
        {"title": "Toy Story", "type": "Movie", "genres": ["Animation", "Family", "Comedy"], "languages": ["English"], "min_age_group": "under 14", "ott_platforms": ["Disney+ Hotstar"]}
    ],
    "mulan": [
        {"title": "Mulan", "type": "Movie", "genres": ["Animation", "Adventure", "Action"], "languages": ["English"], "min_age_group": "under 14", "ott_platforms": ["Disney+ Hotstar"]}
    ],
    "the princess diaries": [
        {"title": "The Princess Diaries", "type": "Movie", "genres": ["Comedy", "Family", "Romance"], "languages": ["English"], "min_age_group": "under 14", "ott_platforms": ["Disney+ Hotstar"]}
    ],
    "curious george": [
        {"title": "Curious George", "type": "Series", "genres": ["Kids", "Animation", "Comedy"], "languages": ["English"], "min_age_group": "under 14", "ott_platforms": ["Prime Video"]}
    ],
    "the incredibles": [
        {"title": "The Incredibles", "type": "Movie", "genres": ["Animation", "Action", "Comedy"], "languages": ["English"], "min_age_group": "under 14", "ott_platforms": ["Disney+ Hotstar"]}
    ],
    "ratatouille": [
        {"title": "Ratatouille", "type": "Movie", "genres": ["Animation", "Comedy", "Family"], "languages": ["English"], "min_age_group": "under 14", "ott_platforms": ["Disney+ Hotstar"]}
    ],
    "enchanted": [
        {"title": "Enchanted", "type": "Movie", "genres": ["Comedy", "Fantasy", "Romance"], "languages": ["English"], "min_age_group": "under 14", "ott_platforms": ["Disney+ Hotstar"]}
    ],
    "walle": [
        {"title": "WALL-E", "type": "Movie", "genres": ["Animation", "Sci-Fi", "Family"], "languages": ["English"], "min_age_group": "under 14", "ott_platforms": ["Disney+ Hotstar"]}
    ],
    "up": [
        {"title": "Up", "type": "Movie", "genres": ["Animation", "Adventure", "Comedy"], "languages": ["English"], "min_age_group": "under 14", "ott_platforms": ["Disney+ Hotstar"]}
    ],
    "tangled": [
        {"title": "Tangled", "type": "Movie", "genres": ["Animation", "Comedy", "Musical"], "languages": ["English"], "min_age_group": "under 14", "ott_platforms": ["Disney+ Hotstar"]}
    ],
    "cars": [
        {"title": "Cars", "type": "Movie", "genres": ["Animation", "Comedy", "Family"], "languages": ["English"], "min_age_group": "under 14", "ott_platforms": ["Disney+ Hotstar"]}
    ],
    "wreck it ralph": [
        {"title": "Wreck-It Ralph", "type": "Movie", "genres": ["Animation", "Comedy", "Family"], "languages": ["English"], "min_age_group": "under 14", "ott_platforms": ["Disney+ Hotstar"]}
    ],
    "monsters university": [
        {"title": "Monsters University", "type": "Movie", "genres": ["Animation", "Comedy", "Family"], "languages": ["English"], "min_age_group": "under 14", "ott_platforms": ["Disney+ Hotstar"]}
    ],
    "frozen": [
        {"title": "Frozen", "type": "Movie", "genres": ["Animation", "Adventure", "Musical"], "languages": ["English"], "min_age_group": "under 14", "ott_platforms": ["Disney+ Hotstar"]}
    ],
    "big hero 6": [
        {"title": "Big Hero 6", "type": "Movie", "genres": ["Animation", "Action", "Comedy"], "languages": ["English"], "min_age_group": "under 14", "ott_platforms": ["Disney+ Hotstar"]}
    ],
    "moana": [
        {"title": "Moana", "type": "Movie", "genres": ["Animation", "Adventure", "Musical"], "languages": ["English"], "min_age_group": "under 14", "ott_platforms": ["Disney+ Hotstar"]}
    ],
    "coco": [
        {"title": "Coco", "type": "Movie", "genres": ["Animation", "Family", "Musical"], "languages": ["English"], "min_age_group": "under 14", "ott_platforms": ["Disney+ Hotstar"]}
    ],
    "onward": [
        {"title": "Onward", "type": "Movie", "genres": ["Animation", "Adventure", "Fantasy"], "languages": ["English"], "min_age_group": "under 14", "ott_platforms": ["Disney+ Hotstar"]}
    ],
    "raya and the last dragon": [
        {"title": "Raya and the Last Dragon", "type": "Movie", "genres": ["Animation", "Action", "Adventure"], "languages": ["English"], "min_age_group": "under 14", "ott_platforms": ["Disney+ Hotstar"]}
    ],
    "creulla": [
        {"title": "Cruella", "type": "Movie", "genres": ["Comedy", "Crime", "Drama"], "languages": ["English"], "min_age_group": "14-18", "ott_platforms": ["Disney+ Hotstar"]}
    ],
    "luca": [
        {"title": "Luca", "type": "Movie", "genres": ["Animation", "Comedy", "Family"], "languages": ["English"], "min_age_group": "under 14", "ott_platforms": ["Disney+ Hotstar"]}
    ],
    "encanto": [
        {"title": "Encanto", "type": "Movie", "genres": ["Animation", "Comedy", "Musical"], "languages": ["English"], "min_age_group": "under 14", "ott_platforms": ["Disney+ Hotstar"]}
    ],
    "turning red": [
        {"title": "Turning Red", "type": "Movie", "genres": ["Animation", "Comedy", "Family"], "languages": ["English"], "min_age_group": "under 14", "ott_platforms": ["Disney+ Hotstar"]}
    ],
    "elemental": [
        {"title": "Elemental", "type": "Movie", "genres": ["Animation", "Comedy", "Family", "Romance"], "languages": ["English"], "min_age_group": "under 14", "ott_platforms": ["Disney+ Hotstar"]}
    ],
    "mahavtaara narasimha": [
        {"title": "Mahavatara Narasimha", "type": "Movie", "genres": ["Animation", "Devotional"], "languages": ["Hindi", "Sanskrit"], "min_age_group": "under 14", "ott_platforms": ["YouTube", "JioCinema"]}
    ],
    "mahavatara narasimha": [
        {"title": "Mahavatara Narasimha", "type": "Movie", "genres": ["Animation", "Devotional"], "languages": ["Hindi", "Sanskrit"], "min_age_group": "under 14", "ott_platforms": ["YouTube", "JioCinema"]}
    ],
    "broklyn 99": [
        {"title": "Brooklyn Nine-Nine", "type": "Series", "genres": ["Comedy", "Crime"], "languages": ["English"], "min_age_group": "14-18", "ott_platforms": ["Netflix"]}
    ],
    "brooklyn 99": [
        {"title": "Brooklyn Nine-Nine", "type": "Series", "genres": ["Comedy", "Crime"], "languages": ["English"], "min_age_group": "14-18", "ott_platforms": ["Netflix"]}
    ],
    "the big bang theory": [
        {"title": "The Big Bang Theory", "type": "Series", "genres": ["Comedy"], "languages": ["English"], "min_age_group": "14-18", "ott_platforms": ["Netflix"]}
    ],
    "big bang theory": [
        {"title": "The Big Bang Theory", "type": "Series", "genres": ["Comedy"], "languages": ["English"], "min_age_group": "14-18", "ott_platforms": ["Netflix"]}
    ],
    "just like heaven": [
        {"title": "Just Like Heaven", "type": "Movie", "genres": ["Romance", "Comedy", "Fantasy"], "languages": ["English"], "min_age_group": "14-18", "ott_platforms": ["Prime Video"]}
    ],
    "jab we met": [
        {"title": "Jab We Met", "type": "Movie", "genres": ["Romance", "Comedy", "Drama"], "languages": ["Hindi"], "min_age_group": "under 14", "ott_platforms": ["Netflix", "Prime Video"]}
    ],
    "avengers stranger things": [
        {"title": "Stranger Things", "type": "Series", "genres": ["Sci-Fi", "Horror", "Drama"], "languages": ["English"], "min_age_group": "14-18", "ott_platforms": ["Netflix"]},
        {"title": "The Avengers", "type": "Movie", "genres": ["Action", "Sci-Fi"], "languages": ["English", "Hindi"], "min_age_group": "under 14", "ott_platforms": ["Disney+ Hotstar"]}
    ],
    "marvel": [
        {"title": "The Avengers", "type": "Movie", "genres": ["Action", "Sci-Fi"], "languages": ["English", "Hindi"], "min_age_group": "under 14", "ott_platforms": ["Disney+ Hotstar"]}
    ],
    "true beauty": [
        {"title": "True Beauty", "type": "Series", "genres": ["Comedy", "Romance", "Drama"], "languages": ["Korean", "English"], "min_age_group": "14-18", "ott_platforms": ["Netflix"]}
    ],
    "billie eilish hit me hard and soft": [
        {"title": "Billie Eilish: Hit Me Hard and Soft Live", "type": "Series", "genres": ["Musical", "Documentary"], "languages": ["English"], "min_age_group": "under 14", "ott_platforms": ["Disney+", "YouTube"]}
    ],
    "nuvvu naaku nachavu": [
        {"title": "Nuvvu Naaku Nachavu", "type": "Movie", "genres": ["Comedy", "Drama", "Romance"], "languages": ["Telugu"], "min_age_group": "under 14", "ott_platforms": ["Disney+ Hotstar"]}
    ],
    "spider-man homecoming": [
        {"title": "Spider-Man: Homecoming", "type": "Movie", "genres": ["Action", "Adventure", "Sci-Fi"], "languages": ["English", "Hindi"], "min_age_group": "under 14", "ott_platforms": ["Netflix", "Disney+ Hotstar"]}
    ],
    "the office": [
        {"title": "The Office", "type": "Series", "genres": ["Comedy"], "languages": ["English"], "min_age_group": "14-18", "ott_platforms": ["Prime Video", "Netflix"]}
    ],
    "yeh jawaani hai deewani": [
        {"title": "Yeh Jawaani Hai Deewani", "type": "Movie", "genres": ["Romance", "Comedy", "Drama"], "languages": ["Hindi"], "min_age_group": "14-18", "ott_platforms": ["Netflix", "Prime Video"]}
    ],
    "yeh jawaani hain deewani": [
        {"title": "Yeh Jawaani Hai Deewani", "type": "Movie", "genres": ["Romance", "Comedy", "Drama"], "languages": ["Hindi"], "min_age_group": "14-18", "ott_platforms": ["Netflix", "Prime Video"]}
    ],
    "wishes could kill": [
        {"title": "If Wishes Could Kill", "type": "Series", "genres": ["Horror", "Mystery", "Thriller"], "languages": ["Korean"], "min_age_group": "14-18", "ott_platforms": ["Netflix"]}
    ],
    "baubhali": [
        {"title": "Baahubali: The Beginning", "type": "Movie", "genres": ["Action", "Drama", "Fantasy"], "languages": ["Telugu", "Hindi"], "min_age_group": "14-18", "ott_platforms": ["Disney+ Hotstar", "Netflix"]}
    ],
    "mr.perfect": [
        {"title": "Mr. Perfect", "type": "Movie", "genres": ["Romance", "Comedy", "Drama"], "languages": ["Telugu"], "min_age_group": "14-18", "ott_platforms": ["Disney+ Hotstar"]}
    ],
    "minions": [
        {"title": "Minions", "type": "Movie", "genres": ["Animation", "Comedy", "Adventure"], "languages": ["English"], "min_age_group": "under 14", "ott_platforms": ["Prime Video"]}
    ],
    "odd squad": [
        {"title": "Odd Squad", "type": "Series", "genres": ["Kids", "Comedy", "Sci-Fi"], "languages": ["English"], "min_age_group": "under 14", "ott_platforms": ["Netflix"]}
    ],
    "lilo and stitch": [
        {"title": "Lilo & Stitch", "type": "Movie", "genres": ["Animation", "Sci-Fi", "Family"], "languages": ["English"], "min_age_group": "under 14", "ott_platforms": ["Disney+ Hotstar"]}
    ],
    "dora and the search for sol dorado": [
        {"title": "Dora and the Lost City of Gold", "type": "Movie", "genres": ["Adventure", "Comedy", "Family"], "languages": ["English"], "min_age_group": "under 14", "ott_platforms": ["Prime Video"]}
    ],
    "kamali from nadukaveri and wild child": [
        {"title": "Kamali From Nadukaveri", "type": "Movie", "genres": ["Drama"], "languages": ["Tamil"], "min_age_group": "under 14", "ott_platforms": ["ZEE5"]},
        {"title": "Wild Child", "type": "Movie", "genres": ["Comedy", "Romance"], "languages": ["English"], "min_age_group": "14-18", "ott_platforms": ["Prime Video"]}
    ],
    "vampire diaries": [
        {"title": "The Vampire Diaries", "type": "Series", "genres": ["Drama", "Fantasy", "Romance"], "languages": ["English"], "min_age_group": "14-18", "ott_platforms": ["Netflix"]}
    ],
    "the vampire diaries": [
        {"title": "The Vampire Diaries", "type": "Series", "genres": ["Drama", "Fantasy", "Romance"], "languages": ["English"], "min_age_group": "14-18", "ott_platforms": ["Netflix"]}
    ],
    "off campus": [
        {"title": "Off Campus", "type": "Series", "genres": ["Drama", "Romance"], "languages": ["English"], "min_age_group": "18-30", "ott_platforms": ["Prime Video"]}
    ],
    "vaazha": [
        {"title": "Vaazha", "type": "Movie", "genres": ["Comedy", "Drama"], "languages": ["Malayalam"], "min_age_group": "14-18", "ott_platforms": ["Disney+ Hotstar"]}
    ],
    "yevade subramanyam": [
        {"title": "Yevade Subramanyam", "type": "Movie", "genres": ["Drama", "Comedy"], "languages": ["Telugu"], "min_age_group": "14-18", "ott_platforms": ["Prime Video"]}
    ],
    "tamasha": [
        {"title": "Tamasha", "type": "Movie", "genres": ["Drama", "Romance"], "languages": ["Hindi"], "min_age_group": "14-18", "ott_platforms": ["Netflix"]}
    ],
    "premam": [
        {"title": "Premam", "type": "Movie", "genres": ["Romance", "Comedy", "Drama"], "languages": ["Malayalam"], "min_age_group": "14-18", "ott_platforms": ["Disney+ Hotstar"]}
    ],
    "humble politician nograj": [
        {"title": "Humble Politician Nograj", "type": "Movie", "genres": ["Comedy", "Satire"], "languages": ["Kannada"], "min_age_group": "14-18", "ott_platforms": ["Prime Video"]}
    ],
    "fidaa": [
        {"title": "Fidaa", "type": "Movie", "genres": ["Romance", "Drama"], "languages": ["Telugu"], "min_age_group": "under 14", "ott_platforms": ["Disney+ Hotstar"]}
    ],
    "godavari": [
        {"title": "Godavari", "type": "Movie", "genres": ["Romance", "Drama"], "languages": ["Telugu"], "min_age_group": "under 14", "ott_platforms": ["YouTube"]}
    ],
    "business proposal": [
        {"title": "Business Proposal", "type": "Series", "genres": ["Romance", "Comedy"], "languages": ["Korean"], "min_age_group": "14-18", "ott_platforms": ["Netflix"]}
    ],
    "prison break": [
        {"title": "Prison Break", "type": "Series", "genres": ["Action", "Crime", "Drama"], "languages": ["English"], "min_age_group": "18-30", "ott_platforms": ["Netflix"]}
    ],
    "sirai": [
        {"title": "Sirai", "type": "Movie", "genres": ["Drama"], "languages": ["Tamil"], "min_age_group": "14-18", "ott_platforms": ["SunNXT"]}
    ],
    "unakkum ennakkum": [
        {"title": "Something Something... Unakkum Ennakkum", "type": "Movie", "genres": ["Romance", "Comedy", "Drama"], "languages": ["Tamil"], "min_age_group": "under 14", "ott_platforms": ["SunNXT"]}
    ],
    "santosh subramaniam": [
        {"title": "Santosh Subramaniam", "type": "Movie", "genres": ["Romance", "Comedy", "Drama"], "languages": ["Tamil"], "min_age_group": "under 14", "ott_platforms": ["SunNXT"]}
    ],
    "karupu": [
        {"title": "Karuppan", "type": "Movie", "genres": ["Action", "Drama", "Romance"], "languages": ["Tamil"], "min_age_group": "14-18", "ott_platforms": ["Prime Video"]}
    ],
    "hangover": [
        {"title": "The Hangover", "type": "Movie", "genres": ["Comedy"], "languages": ["English"], "min_age_group": "18-30", "ott_platforms": ["Netflix"]}
    ],
    "bridgerton": [
        {"title": "Bridgerton", "type": "Series", "genres": ["Drama", "Romance"], "languages": ["English"], "min_age_group": "18-30", "ott_platforms": ["Netflix"]}
    ],
    "bloodhounds": [
        {"title": "Bloodhounds", "type": "Series", "genres": ["Action", "Crime", "Thriller"], "languages": ["Korean"], "min_age_group": "18-30", "ott_platforms": ["Netflix"]}
    ],
    "sanam teri kasam": [
        {"title": "Sanam Teri Kasam", "type": "Movie", "genres": ["Romance", "Drama"], "languages": ["Hindi"], "min_age_group": "14-18", "ott_platforms": ["JioCinema"]}
    ],
    "darlings": [
        {"title": "Darlings", "type": "Movie", "genres": ["Comedy", "Drama", "Thriller"], "languages": ["Hindi"], "min_age_group": "18-30", "ott_platforms": ["Netflix"]}
    ],
    "single paapa": [
        {"title": "Single Paapa", "type": "Movie", "genres": ["Comedy", "Drama"], "languages": ["Kannada"], "min_age_group": "under 14", "ott_platforms": ["Prime Video"]}
    ],
    "hi nanna": [
        {"title": "Hi Nanna", "type": "Movie", "genres": ["Drama", "Romance"], "languages": ["Telugu"], "min_age_group": "under 14", "ott_platforms": ["Netflix"]}
    ],
    "pagglait": [
        {"title": "Pagglait", "type": "Movie", "genres": ["Comedy", "Drama"], "languages": ["Hindi"], "min_age_group": "under 14", "ott_platforms": ["Netflix"]}
    ],
    "rama shama bhama": [
        {"title": "Rama Shama Bhama", "type": "Movie", "genres": ["Comedy"], "languages": ["Kannada"], "min_age_group": "under 14", "ott_platforms": ["YouTube"]}
    ],
    "om": [
        {"title": "Om", "type": "Movie", "genres": ["Action", "Drama"], "languages": ["Kannada"], "min_age_group": "18-30", "ott_platforms": ["YouTube"]}
    ],
    "sshh": [
        {"title": "Sshg", "type": "Movie", "genres": ["Horror", "Mystery"], "languages": ["Kannada"], "min_age_group": "14-18", "ott_platforms": ["YouTube"]}
    ],
    "booth bangla": [
        {"title": "Bhoot Bangla", "type": "Movie", "genres": ["Comedy", "Horror"], "languages": ["Hindi"], "min_age_group": "under 14", "ott_platforms": ["Netflix"]}
    ],
    "amruthavarshini": [
        {"title": "Amruthavarshini", "type": "Movie", "genres": ["Drama", "Thriller"], "languages": ["Kannada"], "min_age_group": "14-18", "ott_platforms": ["YouTube"]}
    ],
    "criminal justice": [
        {"title": "Criminal Justice", "type": "Series", "genres": ["Crime", "Drama", "Mystery"], "languages": ["Hindi"], "min_age_group": "18-30", "ott_platforms": ["Disney+ Hotstar"]}
    ],
    "cid": [
        {"title": "CID", "type": "Series", "genres": ["Action", "Crime", "Mystery"], "languages": ["Hindi"], "min_age_group": "under 14", "ott_platforms": ["SonyLIV"]}
    ],
    "hera pheri": [
        {"title": "Hera Pheri", "type": "Movie", "genres": ["Comedy"], "languages": ["Hindi"], "min_age_group": "under 14", "ott_platforms": ["Prime Video"]}
    ],
    "dark": [
        {"title": "Dark", "type": "Series", "genres": ["Sci-Fi", "Mystery", "Thriller"], "languages": ["German", "English"], "min_age_group": "18-30", "ott_platforms": ["Netflix"]}
    ],
    "nagara haavu": [
        {"title": "Nagarahavu", "type": "Movie", "genres": ["Drama"], "languages": ["Kannada"], "min_age_group": "under 14", "ott_platforms": ["YouTube"]}
    ],
    "mentalist": [
        {"title": "The Mentalist", "type": "Series", "genres": ["Crime", "Drama", "Mystery"], "languages": ["English"], "min_age_group": "14-18", "ott_platforms": ["Prime Video"]}
    ],
    "black mirror": [
        {"title": "Black Mirror", "type": "Series", "genres": ["Sci-Fi", "Drama", "Thriller"], "languages": ["English"], "min_age_group": "18-30", "ott_platforms": ["Netflix"]}
    ],
    "bhakta prahalada": [
        {"title": "Bhakta Prahlada", "type": "Movie", "genres": ["Drama", "Devotional"], "languages": ["Telugu"], "min_age_group": "under 14", "ott_platforms": ["YouTube"]}
    ],
    "gulak": [
        {"title": "Gullak", "type": "Series", "genres": ["Comedy", "Drama"], "languages": ["Hindi"], "min_age_group": "under 14", "ott_platforms": ["SonyLIV"]}
    ],
    "uri": [
        {"title": "Uri: The Surgical Strike", "type": "Movie", "genres": ["Action", "Drama"], "languages": ["Hindi"], "min_age_group": "14-18", "ott_platforms": ["ZEE5"]}
    ],
    "anta": [
        {"title": "Anta", "type": "Movie", "genres": ["Action", "Crime"], "languages": ["Kannada"], "min_age_group": "18-30", "ott_platforms": ["YouTube"]}
    ],
    "the impossible spy": [
        {"title": "The Impossible Spy", "type": "Movie", "genres": ["Biography", "Drama"], "languages": ["English"], "min_age_group": "14-18", "ott_platforms": ["Prime Video"]}
    ],
    "gangs of wasseypur": [
        {"title": "Gangs of Wasseypur", "type": "Movie", "genres": ["Action", "Crime", "Drama"], "languages": ["Hindi"], "min_age_group": "18-30", "ott_platforms": ["Netflix"]}
    ],
    "david attenborough's series on nature": [
        {"title": "Our Planet", "type": "Series", "genres": ["Documentary"], "languages": ["English"], "min_age_group": "under 14", "ott_platforms": ["Netflix"]}
    ],
    "hidden figures": [
        {"title": "Hidden Figures", "type": "Movie", "genres": ["Biography", "Drama", "History"], "languages": ["English"], "min_age_group": "under 14", "ott_platforms": ["Disney+ Hotstar"]}
    ],
    "ford vs ferrari": [
        {"title": "Ford v Ferrari", "type": "Movie", "genres": ["Action", "Biography", "Drama"], "languages": ["English"], "min_age_group": "14-18", "ott_platforms": ["Disney+ Hotstar"]}
    ],
    "good doctor": [
        {"title": "The Good Doctor", "type": "Series", "genres": ["Drama"], "languages": ["English"], "min_age_group": "14-18", "ott_platforms": ["SonyLIV", "Prime Video"]}
    ],
    "forest gump": [
        {"title": "Forrest Gump", "type": "Movie", "genres": ["Romance", "Drama"], "languages": ["English"], "min_age_group": "14-18", "ott_platforms": ["Prime Video"]}
    ],
    "my autograph": [
        {"title": "My Autograph", "type": "Movie", "genres": ["Drama", "Romance"], "languages": ["Kannada"], "min_age_group": "under 14", "ott_platforms": ["YouTube"]}
    ],
    "tare zamen pe": [
        {"title": "Taare Zameen Par", "type": "Movie", "genres": ["Drama", "Family"], "languages": ["Hindi"], "min_age_group": "under 14", "ott_platforms": ["Netflix"]}
    ],
    "matte haditu kogile": [
        {"title": "Matte Haditu Kogile", "type": "Movie", "genres": ["Drama", "Musical"], "languages": ["Kannada"], "min_age_group": "under 14", "ott_platforms": ["YouTube"]}
    ],
    "gowri ganesha": [
        {"title": "Gauri Ganesha", "type": "Movie", "genres": ["Comedy"], "languages": ["Kannada"], "min_age_group": "under 14", "ott_platforms": ["YouTube"]}
    ],
    "salaar": [
        {"title": "Salaar: Part 1 - Ceasefire", "type": "Movie", "genres": ["Action", "Thriller"], "languages": ["Telugu", "Hindi", "Kannada", "Tamil", "Malayalam"], "min_age_group": "18-30", "ott_platforms": ["Netflix"]}
    ],
    "andaz apna apna": [
        {"title": "Andaz Apna Apna", "type": "Movie", "genres": ["Comedy", "Romance"], "languages": ["Hindi"], "min_age_group": "under 14", "ott_platforms": ["Prime Video"]}
    ],
    "manmadhudu": [
        {"title": "Manmadhudu", "type": "Movie", "genres": ["Romance", "Comedy"], "languages": ["Telugu"], "min_age_group": "under 14", "ott_platforms": ["Disney+ Hotstar"]}
    ],
    "malleshwari": [
        {"title": "Malliswari", "type": "Movie", "genres": ["Romance", "Comedy"], "languages": ["Telugu"], "min_age_group": "under 14", "ott_platforms": ["YouTube"]}
    ],
    "an evening to remember": [
        {"title": "An Evening to Remember", "type": "Movie", "genres": ["Romance", "Drama"], "languages": ["English"], "min_age_group": "14-18", "ott_platforms": ["Prime Video"]}
    ],
    "hebbet ramakka": [
        {"title": "Hebbet Ramakka", "type": "Movie", "genres": ["Drama"], "languages": ["Kannada"], "min_age_group": "under 14", "ott_platforms": ["YouTube"]}
    ],
    "ganeshana maduve": [
        {"title": "Ganeshana Maduve", "type": "Movie", "genres": ["Comedy"], "languages": ["Kannada"], "min_age_group": "under 14", "ott_platforms": ["YouTube"]}
    ],
    "pyaar ka punchnama": [
        {"title": "Pyaar Ka Punchnama", "type": "Movie", "genres": ["Comedy", "Romance"], "languages": ["Hindi"], "min_age_group": "18-30", "ott_platforms": ["Netflix"]}
    ],
    "apthamitra": [
        {"title": "Apthamitra", "type": "Movie", "genres": ["Horror", "Thriller"], "languages": ["Kannada"], "min_age_group": "14-18", "ott_platforms": ["Disney+ Hotstar"]}
    ],
    "housemaid": [
        {"title": "The Housemaid", "type": "Movie", "genres": ["Thriller"], "languages": ["Korean"], "min_age_group": "18-30", "ott_platforms": ["Prime Video"]}
    ],
    "the god father": [
        {"title": "The Godfather", "type": "Movie", "genres": ["Crime", "Drama"], "languages": ["English"], "min_age_group": "18-30", "ott_platforms": ["Prime Video"]}
    ],
    "star wars": [
        {"title": "Star Wars: Episode IV - A New Hope", "type": "Movie", "genres": ["Sci-Fi", "Adventure", "Action"], "languages": ["English"], "min_age_group": "under 14", "ott_platforms": ["Disney+ Hotstar"]}
    ],
    "indiana jones": [
        {"title": "Raiders of the Lost Ark", "type": "Movie", "genres": ["Action", "Adventure"], "languages": ["English"], "min_age_group": "under 14", "ott_platforms": ["Disney+ Hotstar"]}
    ],
    "bommarillu": [
        {"title": "Bommarillu", "type": "Movie", "genres": ["Romance", "Comedy", "Drama"], "languages": ["Telugu"], "min_age_group": "under 14", "ott_platforms": ["Disney+ Hotstar"]}
    ],
    "swayamkrushi": [
        {"title": "Swayamkrushi", "type": "Movie", "genres": ["Drama"], "languages": ["Telugu"], "min_age_group": "under 14", "ott_platforms": ["YouTube"]}
    ],
    "swarnakamalam": [
        {"title": "Swarnakamalam", "type": "Movie", "genres": ["Romance", "Drama", "Musical"], "languages": ["Telugu"], "min_age_group": "under 14", "ott_platforms": ["YouTube"]}
    ],
    "nirnayam": [
        {"title": "Nirnayam", "type": "Movie", "genres": ["Action", "Thriller"], "languages": ["Telugu"], "min_age_group": "14-18", "ott_platforms": ["YouTube"]}
    ],
    "taskaree :the smuggler's web": [
        {"title": "Taskaree: The Smuggler's Web", "type": "Movie", "genres": ["Action", "Crime"], "languages": ["Malayalam"], "min_age_group": "18-30", "ott_platforms": ["Prime Video"]}
    ],
    "conjuring: last rites": [
        {"title": "The Conjuring: Last Rites", "type": "Movie", "genres": ["Horror", "Thriller"], "languages": ["English"], "min_age_group": "18-30", "ott_platforms": ["Max"]}
    ],
    "3 bhk": [
        {"title": "3 BHK", "type": "Movie", "genres": ["Drama", "Comedy"], "languages": ["Hindi"], "min_age_group": "14-18", "ott_platforms": ["Prime Video"]}
    ],
    "leo": [
        {"title": "Leo", "type": "Movie", "genres": ["Action", "Thriller"], "languages": ["Tamil", "Hindi", "Telugu", "Kannada", "Malayalam"], "min_age_group": "18-30", "ott_platforms": ["Netflix"]}
    ],
    "srikanth": [
        {"title": "Srikanth", "type": "Movie", "genres": ["Biography", "Drama"], "languages": ["Hindi"], "min_age_group": "under 14", "ott_platforms": ["Netflix"]}
    ],
    "vadakkan": [
        {"title": "Vadakkan", "type": "Movie", "genres": ["Thriller", "Mystery"], "languages": ["Malayalam"], "min_age_group": "14-18", "ott_platforms": ["Disney+ Hotstar"]}
    ],
    "mimi": [
        {"title": "Mimi", "type": "Movie", "genres": ["Comedy", "Drama"], "languages": ["Hindi"], "min_age_group": "14-18", "ott_platforms": ["Netflix"]}
    ],
    "khatal": [
        {"title": "Kathal: A Jackfruit Mystery", "type": "Movie", "genres": ["Comedy", "Drama", "Mystery"], "languages": ["Hindi"], "min_age_group": "under 14", "ott_platforms": ["Netflix"]}
    ],
    "the buckingham murders": [
        {"title": "The Buckingham Murders", "type": "Movie", "genres": ["Crime", "Mystery", "Thriller"], "languages": ["Hindi", "English"], "min_age_group": "18-30", "ott_platforms": ["Netflix"]}
    ],
    "the girl on the train": [
        {"title": "The Girl on the Train", "type": "Movie", "genres": ["Thriller", "Mystery"], "languages": ["English", "Hindi"], "min_age_group": "18-30", "ott_platforms": ["Netflix"]}
    ],
    "vadh": [
        {"title": "Vadh", "type": "Movie", "genres": ["Thriller", "Crime"], "languages": ["Hindi"], "min_age_group": "18-30", "ott_platforms": ["Netflix"]}
    ],
    "vadh 2": [
        {"title": "Vadh", "type": "Movie", "genres": ["Thriller", "Crime"], "languages": ["Hindi"], "min_age_group": "18-30", "ott_platforms": ["Netflix"]}
    ],
    "michael": [
        {"title": "Michael", "type": "Movie", "genres": ["Action", "Thriller"], "languages": ["Tamil", "Telugu", "Kannada", "Malayalam"], "min_age_group": "18-30", "ott_platforms": ["Aha"]}
    ],
    "chor nikal ke bhaaga": [
        {"title": "Chor Nikal Ke Bhaga", "type": "Movie", "genres": ["Thriller", "Heist"], "languages": ["Hindi"], "min_age_group": "18-30", "ott_platforms": ["Netflix"]}
    ],
    "jigra": [
        {"title": "Jigra", "type": "Movie", "genres": ["Action", "Drama", "Thriller"], "languages": ["Hindi"], "min_age_group": "14-18", "ott_platforms": ["Netflix"]}
    ],
    "major": [
        {"title": "Major", "type": "Movie", "genres": ["Action", "Biography", "Drama"], "languages": ["Telugu", "Hindi", "Malayalam"], "min_age_group": "14-18", "ott_platforms": ["Netflix"]}
    ],
    "khanjoos makhanjoos": [
        {"title": "Kanjoos Makhichoos", "type": "Movie", "genres": ["Comedy", "Drama"], "languages": ["Hindi"], "min_age_group": "under 14", "ott_platforms": ["ZEE5"]}
    ],
    "farzi": [
        {"title": "Farzi", "type": "Series", "genres": ["Thriller", "Crime", "Comedy"], "languages": ["Hindi"], "min_age_group": "18-30", "ott_platforms": ["Prime Video"]}
    ],
    "alice in boderland": [
        {"title": "Alice in Borderland", "type": "Series", "genres": ["Sci-Fi", "Thriller", "Action"], "languages": ["Japanese", "English"], "min_age_group": "18-30", "ott_platforms": ["Netflix"]}
    ],
    "beast": [
        {"title": "Beast", "type": "Movie", "genres": ["Action", "Thriller"], "languages": ["Tamil", "Hindi", "Telugu", "Kannada", "Malayalam"], "min_age_group": "14-18", "ott_platforms": ["Netflix"]}
    ],
    "the house next door": [
        {"title": "The House Next Door", "type": "Movie", "genres": ["Horror", "Thriller"], "languages": ["Hindi", "Tamil"], "min_age_group": "18-30", "ott_platforms": ["Netflix"]}
    ],
    "alive": [
        {"title": "#Alive", "type": "Movie", "genres": ["Horror", "Thriller"], "languages": ["Korean"], "min_age_group": "18-30", "ott_platforms": ["Netflix"]}
    ],
    "thumbbad": [
        {"title": "Tumbbad", "type": "Movie", "genres": ["Horror", "Fantasy", "Drama"], "languages": ["Hindi"], "min_age_group": "18-30", "ott_platforms": ["Prime Video"]}
    ],
    "veerakesari": [
        {"title": "Veerakesari", "type": "Movie", "genres": ["Historical", "Action"], "languages": ["Kannada"], "min_age_group": "under 14", "ott_platforms": ["YouTube"]}
    ],
    "krishnagaarudi": [
        {"title": "Krishnagarudi", "type": "Movie", "genres": ["Drama"], "languages": ["Kannada"], "min_age_group": "under 14", "ott_platforms": ["YouTube"]}
    ],
    "grihabhanga": [
        {"title": "Grihabhanga", "type": "Series", "genres": ["Drama"], "languages": ["Kannada"], "min_age_group": "14-18", "ott_platforms": ["YouTube"]}
    ],
    "maayamruga": [
        {"title": "Mayamruga", "type": "Series", "genres": ["Drama"], "languages": ["Kannada"], "min_age_group": "14-18", "ott_platforms": ["YouTube"]}
    ],
    "mayamruga": [
        {"title": "Mayamruga", "type": "Series", "genres": ["Drama"], "languages": ["Kannada"], "min_age_group": "14-18", "ott_platforms": ["YouTube"]}
    ],
    "saranni": [
        {"title": "Saranya", "type": "Series", "genres": ["Drama"], "languages": ["Kannada"], "min_age_group": "14-18", "ott_platforms": ["YouTube"]}
    ],
    "gowri kalyana": [
        {"title": "Gowri Kalyana", "type": "Series", "genres": ["Drama"], "languages": ["Kannada"], "min_age_group": "under 14", "ott_platforms": ["YouTube"]}
    ],
    "nanda gokula": [
        {"title": "Nanda Gokula", "type": "Series", "genres": ["Drama"], "languages": ["Kannada"], "min_age_group": "under 14", "ott_platforms": ["YouTube"]}
    ],
    "krishnadevaraya": [
        {"title": "Sri Krishnadevaraya", "type": "Movie", "genres": ["Historical", "Biography"], "languages": ["Kannada"], "min_age_group": "under 14", "ott_platforms": ["YouTube"]}
    ],
    "gejjepoojri": [
        {"title": "Gejje Pooje", "type": "Movie", "genres": ["Drama", "Musical"], "languages": ["Kannada"], "min_age_group": "14-18", "ott_platforms": ["YouTube"]}
    ],
    "zerax": [
        {"title": "Zerax", "type": "Movie", "genres": ["Sci-Fi", "Action"], "languages": ["English"], "min_age_group": "14-18", "ott_platforms": ["YouTube"]}
    ],
    "papa pandu": [
        {"title": "Papa Pandu", "type": "Series", "genres": ["Comedy"], "languages": ["Kannada"], "min_age_group": "under 14", "ott_platforms": ["YouTube"]}
    ],
    "bootatyana maga ayyu": [
        {"title": "Bhootayyana Maga Ayyu", "type": "Movie", "genres": ["Drama"], "languages": ["Kannada"], "min_age_group": "under 14", "ott_platforms": ["YouTube"]}
    ],
    "sharapanjara": [
        {"title": "Sharapanjara", "type": "Movie", "genres": ["Drama"], "languages": ["Kannada"], "min_age_group": "14-18", "ott_platforms": ["YouTube"]}
    ],
    "vamshavriksha": [
        {"title": "Vamshavriksha", "type": "Movie", "genres": ["Drama"], "languages": ["Kannada"], "min_age_group": "14-18", "ott_platforms": ["YouTube"]}
    ],
    "ghatashraddha": [
        {"title": "Ghatashraddha", "type": "Movie", "genres": ["Drama"], "languages": ["Kannada"], "min_age_group": "14-18", "ott_platforms": ["YouTube"]}
    ],
    "mukta mukta": [
        {"title": "Mukta Mukta", "type": "Series", "genres": ["Drama"], "languages": ["Kannada"], "min_age_group": "14-18", "ott_platforms": ["YouTube"]}
    ],
    "karna": [
        {"title": "Karna", "type": "Movie", "genres": ["Action", "Drama"], "languages": ["Kannada"], "min_age_group": "14-18", "ott_platforms": ["YouTube"]}
    ],
    "bhajrangi bhaijaan": [
        {"title": "Bajrangi Bhaijaan", "type": "Movie", "genres": ["Drama", "Comedy", "Action"], "languages": ["Hindi"], "min_age_group": "under 14", "ott_platforms": ["Disney+ Hotstar"]}
    ],
    "singham": [
        {"title": "Singham", "type": "Movie", "genres": ["Action", "Drama"], "languages": ["Hindi"], "min_age_group": "14-18", "ott_platforms": ["Prime Video"]}
    ],
    "paapanasam": [
        {"title": "Papanasam", "type": "Movie", "genres": ["Thriller", "Drama"], "languages": ["Tamil"], "min_age_group": "14-18", "ott_platforms": ["Prime Video"]}
    ]
}

def main():
    print("Starting data cleaning pipeline...")
    excel_path = "data_for_ai_project.xlsx"
    if not os.path.exists(excel_path):
        print(f"Error: {excel_path} not found.")
        return

    df = pd.read_excel(excel_path)
    print(f"Loaded Excel data of shape {df.shape}")

    # Standardize Excel structure
    cleaned_rows = []
    unique_content = {}  # Title -> Metadata dict

    # We will build clean content catalog first
    # Add all predefined content metadata to the unique_content database
    for key, items in CONTENT_DATABASE.items():
        for item in items:
            title = item["title"]
            if title not in unique_content:
                unique_content[title] = {
                    "title": title,
                    "type": item["type"],
                    "genres": ",".join(item["genres"]),
                    "languages": ",".join(item["languages"]),
                    "min_age_group": item["min_age_group"],
                    "ott_platforms": ",".join(item["ott_platforms"])
                }

    # Process each user row
    for index, row in df.iterrows():
        age_grp = str(row.get('age group', 'under 14')).strip().lower()
        if age_grp not in ['under 14', '14-18', '18-30', '30-60', 'above 60']:
            age_grp = 'under 14'

        pref_genres = clean_genre(row.get('the top 3 genres watched', ''))
        pref_langs = clean_language(row.get('language you mostly watch content in', ''))
        preference = clean_preference(row.get('Entertainment preference', ''))

        # Extract liked content
        liked_titles = []
        content_cols = [
            'top favorite/comfort movie and series', 
            'top favorite/comfort series', 
            'current favorite or recent obsession', 
            'top 4 favorite/comfort movies'
        ]

        for col in content_cols:
            val = row.get(col, '')
            if pd.notna(val) and str(val).strip() and str(val).lower() != 'nan':
                parts = [p.strip().lower() for p in str(val).split(',') if p.strip()]
                for part in parts:
                    # check exact match in database
                    if part in CONTENT_DATABASE:
                        for c_item in CONTENT_DATABASE[part]:
                            liked_titles.append(c_item["title"])
                    else:
                        # fuzzy lookup or spelling correction check
                        # If a spelling variation exists or substring, we can try to map it.
                        matched = False
                        for db_key in CONTENT_DATABASE:
                            if part == db_key or db_key in part or part in db_key:
                                for c_item in CONTENT_DATABASE[db_key]:
                                    liked_titles.append(c_item["title"])
                                matched = True
                                break
                        if not matched and len(part) > 2:
                            # clean title case for unseen
                            title_name = part.title()
                            liked_titles.append(title_name)
                            if title_name not in unique_content:
                                unique_content[title_name] = {
                                    "title": title_name,
                                    "type": "Movie", # default fallback
                                    "genres": ",".join(pref_genres) if pref_genres else "Drama",
                                    "languages": ",".join(pref_langs) if pref_langs else "English",
                                    "min_age_group": "under 14",
                                    "ott_platforms": "YouTube" # default fallback
                                }

        liked_titles = list(set(liked_titles))
        liked_titles_str = ",".join(liked_titles)

        cleaned_rows.append({
            "user_id": index,
            "age_group": age_grp,
            "preferred_genres": ",".join(pref_genres),
            "preferred_languages": ",".join(pref_langs),
            "preference": preference,
            "liked_content": liked_titles_str
        })

    # Save cleaned files
    df_cleaned_users = pd.DataFrame(cleaned_rows)
    df_cleaned_content = pd.DataFrame(unique_content.values())

    df_cleaned_users.to_csv("cleaned_user_profiles.csv", index=False)
    df_cleaned_content.to_csv("cleaned_content.csv", index=False)

    print(f"Cleaned user profiles saved (shape: {df_cleaned_users.shape})")
    print(f"Cleaned content catalog saved (shape: {df_cleaned_content.shape})")
    print("Data cleaning complete.")

if __name__ == "__main__":
    main()
