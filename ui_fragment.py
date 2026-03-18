from oll import ensure_model, run_chain_sentiment, run_chain_rag
import streamlit as st
import pandas as pd
from data_preprocessing_by_title_function import main#, extract_name
import tempfile, os

import hashlib
from typing import Iterable



 
file_name=[]

# --- Page config ---
st.set_page_config(layout="wide")

st.title("GenAI L1 and L3 :blue[cool] project :sunglasses:", anchor=False, text_alignment= "center")

# --- Model init (cached) ---
@st.cache_resource
def load_model():
    ensure_model()
    return True

with st.spinner("Wait for it...", show_time=True):
    load_model()

# --- Layout ---
left, right = st.columns(2, gap="large")


if "ingestion_in_progress" not in st.session_state:
    st.session_state.ingestion_in_progress = False

if "ingested_filenames" not in st.session_state:
    st.session_state.ingested_filenames = set()

# =========================
# LEFT: L1 (Sentiment)
# =========================
@st.fragment  # runs independently when its widgets change
def left_fragment():
    messages01 = st.container() 

    # Chat input
    user_text = messages01.chat_input("say something", key="Leftinput")

        # Prefer session_state to avoid None on rerun
    text = st.session_state.get("Leftinput") or user_text
    if text:
        messages01.chat_message("user").write(text)
        messages01.chat_message("assistant").write_stream(run_chain_sentiment(text))
    else:
        messages01.warning("Please enter the text to get sentiment")

with left:
    st.subheader("L1 project for sentiment analysis :sparkles:", divider="rainbow")
    left_fragment()



@st.fragment  # runs independently when its widgets change
def right_fragment():
    global file_name
    messages = st.container()  # no height arg supported

    # File uploader
    uploaded_files = messages.file_uploader(
        "Upload data",
        accept_multiple_files=True,
        type=["csv", "txt", "xlsx", "pdf"],  # fix: 'xlsx' (not 'xlxs')
        key="right_uploader",
    )
    #print("++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++", uploaded_files, type(uploaded_files))
    # Button to process uploaded files
    if messages.button("Ingestion_Button_Only", disabled=st.session_state.ingestion_in_progress):
        files = st.session_state.get("right_uploader") or uploaded_files
        if files:
            st.session_state.ingestion_in_progress = True
            
            with st.spinner("Ingesting... please wait"):
                for uploaded_file in files:

                    # ---- SIMPLE DUPLICATE NAME CHECK ----
                    if uploaded_file.name in st.session_state.ingested_filenames:
                        st.warning(f"Duplicate file skipped: {uploaded_file.name}")
                        continue

                    st.session_state.ingested_filenames.add(uploaded_file.name)
                    # --------------------------------------

                    name = uploaded_file.name.lower()
                    
                    if name not in file_name:
                        file_name.append(name)

                  
                    file_name+=name
                    if name.endswith(".csv"):
                        df = pd.read_csv(uploaded_file)
                        st.chat_message("user").write(df.head(10))

                    elif name.endswith(".txt"):
                        content = uploaded_file.read().decode("utf-8")
                        for each in content.split(','):
                            messages.chat_message("user").write(each)
                            messages.chat_message("assistant").write_stream(
                                run_chain_sentiment(each)
                            )

                    elif name.endswith(".xlsx"):
                        df = pd.read_excel(uploaded_file, engine="openpyxl")
                        st.chat_message("user").write(df.head(10))

                    elif name.endswith(".pdf"):
                        with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp_file:
                            tmp_file.write(uploaded_file.read())
                            temp_pdf_path = tmp_file.name
                        main(name, temp_pdf_path)

            st.success("Ingestion completed.")
            st.session_state.ingestion_in_progress = False

        else:
            st.warning("Please upload at least one file.")


@st.fragment
def right_chat_fragment():
    messages = st.container()

    # Chat is disabled during ingestion
    user_text_right = messages.chat_input(
        "say something",
        key="rightinput",
        disabled=st.session_state.ingestion_in_progress
    )

    if user_text_right:
        messages.chat_message("user").write(user_text_right)
        print(file_name, user_text_right)
        messages.chat_message("assistant").write_stream(
            run_chain_rag(file_name[0], user_text_right)
        )



with right:
    st.subheader("L3 project for RAG by uploading files :rocket:", divider="rainbow")
    right_fragment()
    right_chat_fragment()



# --- Expander ---
expander = st.expander("See explanation")
expander.write(
    '''
    Left side will be used for sentiment analysis.
    right side will be used to upload file and then ask question from file and userinput
    '''
)