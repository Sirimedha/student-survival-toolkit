import streamlit as st
import gspread
from google.oauth2.service_account import Credentials

SCOPES = [
    "https://googleapis.com",
    "https://googleapis.com"
]

@st.cache_resource
def get_spreadsheet():
    creds_dict = dict(st.secrets["gcp_service_account"])
    creds = Credentials.from_service_account_info(creds_dict, scopes=SCOPES)
    client = gspread.authorize(creds)
    return client.open("Student_Survival_DB")

def get_worksheet(tab_name):
    return get_spreadsheet().worksheet(tab_name)