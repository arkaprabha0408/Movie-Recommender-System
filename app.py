import pandas as pd
import streamlit as st
import pickle
import requests
import time

movies_dict=pickle.load(open('movie_dict.pkl','rb'))
similarity=pickle.load(open('similarity.pkl','rb'))
movies=pd.DataFrame(movies_dict)

# def fetch_poster(movie_id):
#     response=requests.get("https://api.themoviedb.org/3/movie/{}?api_key=9b9f86c698f272c546788159fb48ca69&language=en-US".format(movie_id) )
#     data=response.json()
#     return "https://image.tmdb.org/t/p/w500/"+ data['poster_path']

@st.cache_data(show_spinner=False)
def fetch_poster(movie_id):
    url = f"https://api.themoviedb.org/3/movie/{movie_id}"
    params = {
        "api_key": "9b9f86c698f272c546788159fb48ca69",
        "language": "en-US"
    }
    headers = {
        "User-Agent": "Mozilla/5.0"
    }

    try:
        response = requests.get(url, params=params, headers=headers, timeout=5)
        response.raise_for_status()
        data = response.json()

        if data.get("poster_path"):
            return "https://image.tmdb.org/t/p/w500/" + data["poster_path"]
        else:
            return "https://via.placeholder.com/500x750?text=No+Poster"

    except requests.exceptions.RequestException:
        return "https://via.placeholder.com/500x750?text=Error"


def recommend(movie):
    movie_index=movies[movies['title']==movie].index[0]
    distances=similarity[movie_index]

    top_recommendations=sorted(list(enumerate(distances)),reverse=True,key=lambda x:x[1])[1:6]

    recommend_movies=[]
    recommend_movies_posters = []

    for i in top_recommendations:
        movie_id=movies.iloc[i[0]].movie_id
        recommend_movies.append(movies.iloc[i[0]].title)
        # fetch movie posters from API
        recommend_movies_posters.append(fetch_poster(movie_id))
        time.sleep(0.3)

    return recommend_movies,recommend_movies_posters

st.title('Movie Recommendation System')

selected_movie_name = st.selectbox(
    "Select your movie name: ",
    movies['title'].values,
)

if st.button("Recommend",icon="😃"):
    names,posters=recommend(selected_movie_name)

    col1, col2, col3 = st.columns(3)
    with col1:
        st.markdown(f"<p style='font-size:18px; text-align:center;'>{names[0]}</p>",unsafe_allow_html=True)
        st.image(posters[0])
    with col2:
        st.markdown(f"<p style='font-size:18px; text-align:center;'>{names[1]}</p>",unsafe_allow_html=True)
        st.image(posters[1])
    with col3:
        st.markdown(f"<p style='font-size:18px; text-align:center;'>{names[2]}</p>",unsafe_allow_html=True)
        st.image(posters[2])


