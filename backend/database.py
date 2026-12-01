import certifi
import streamlit as st
from pymongo import MongoClient
from pymongo.server_api import ServerApi
from ytmusicapi import YTMusic


@st.cache_resource
def init_db():
    try:
        mongo_uri = st.secrets["MONGO_URI"]
        client = MongoClient(
            mongo_uri,
            server_api=ServerApi("1"),
            tlsCAFile=certifi.where(),
        )
        client.admin.command("ping")
        return client.musico_db, None
    except Exception:
        return None, "MongoDB is not configured or is unavailable."


@st.cache_resource
def get_yt():
    return YTMusic()
