import streamlit as st
import gspread
from google.oauth2.service_account import Credentials

HOST = "".join(["https://", "www.", "googleapis", ".com", "/auth/"])
SCOPES = [HOST + "spreadsheets", HOST + "drive"]

@st.cache_resource
def get_spreadsheet():
    creds_dict = dict(st.secrets["gcp_service_account"])
    if "private_key" in creds_dict:
        creds_dict["private_key"] = creds_dict["private_key"].replace("\\n", "\n")
    creds = Credentials.from_service_account_info(creds_dict, scopes=SCOPES)
    client = gspread.authorize(creds)
    return client.open("Student_Survival_DB")

def get_worksheet(tab_name):
    return get_spreadsheet().worksheet(tab_name)
