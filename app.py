import pickle
import streamlit as st
import requests

# Function to fetch movie poster using TMDb API
def fetch_poster(movie_id, api_key):
    url = f"https://api.themoviedb.org/3/movie/{movie_id}?api_key={api_key}&language=en-US"
    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        data = response.json()
    except requests.RequestException:
        return None

    poster_path = data.get('poster_path')
    if not poster_path:
        return None

    full_path = f"https://image.tmdb.org/t/p/w500/{poster_path}"
    return full_path

# Function to recommend movies
def recommend(movie, movies, similarity, api_key):
    # Perform case-insensitive search for the movie
    matches = movies[movies['title'].str.lower() == movie.lower()]
    if matches.empty:
        return [], []

    index = matches.index[0]
    distances = sorted(list(enumerate(similarity[index])), reverse=True, key=lambda x: x[1])
    recommended_movies_name = []
    recommended_movies_posters = []
    for i in distances[1:11]:  # Recommend top 5 movies
        movie_id = movies.iloc[i[0]].movie_id
        recommended_movies_posters.append(fetch_poster(movie_id, api_key))
        recommended_movies_name.append(movies.iloc[i[0]].title)

    return recommended_movies_name, recommended_movies_posters

# Streamlit UI
st.header("Movie Recommender System Using Machine Learning")

# Load movie and similarity data
movies = pickle.load(open('artifacts/movies.pkl', 'rb'))
similarity = pickle.load(open('artifacts/similarity.pkl', 'rb'))

# Replace with your actual TMDb API key here
api_key = "1d01ad64ee5e4ddaf720fe0f07c2a879"

# Populate movie list and create dropdown for movie selection
movies_list = movies['title'].values
selected_movie = st.selectbox(
    "Type or select a movie from the dropdown", movies_list
)

# Display recommendations when button is clicked
if st.button('Show Recommendation'):
    recommended_movies_name, recommended_movies_posters = recommend(selected_movie, movies, similarity, api_key)

    # Display recommended movies and posters in rows of 5
    if not recommended_movies_name:
        st.warning("No recommendations found for the selected movie.")
    else:
        # Create rows of columns for displaying posters
        for i in range(0, len(recommended_movies_name), 5):  # 5 movies per row
            row_columns = st.columns(5)  # Creates 5 columns in a row
            for j in range(5):
                if i + j < len(recommended_movies_name):
                    row_columns[j].text(recommended_movies_name[i + j])
                    if recommended_movies_posters[i + j]:
                        row_columns[j].image(recommended_movies_posters[i + j])
                    else:
                        row_columns[j].text("Poster not available.")
