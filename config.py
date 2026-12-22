# ---- MySQL connection settings: change the password to YOUR MySQL password ----
import streamlit as st

DB_HOST = st.secrets["mysql"]["host"]
DB_USER = st.secrets["mysql"]["user"]
DB_PASSWORD = st.secrets["mysql"]["password"]
DB_NAME = st.secrets["mysql"]["database"]
DB_PORT = int(st.secrets["mysql"]["port"])
DB_SSL_CA = st.secrets["mysql"]["ssl_ca"]
