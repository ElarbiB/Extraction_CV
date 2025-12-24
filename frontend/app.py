import json
import os

import requests
import streamlit as st


def _backend_url() -> str:
    return os.getenv("BACKEND_URL", "http://localhost:8000").rstrip("/")


def _call_backend(uploaded_file):
    files = {"file": (uploaded_file.name, uploaded_file.getvalue(), uploaded_file.type)}
    resp = requests.post(f"{_backend_url()}/api/v1/upload-cv", files=files, timeout=60)
    return resp


st.set_page_config(page_title="CV Extractor", layout="centered")
st.title("Application d’Extraction Automatique de CV")

if "cv_data" not in st.session_state:
    st.session_state["cv_data"] = None

page = st.sidebar.radio("Navigation", ["Upload", "Résultat"], index=0)

if page == "Upload":
    st.subheader("Upload")
    uploaded_file = st.file_uploader("Uploader un CV (PDF ou DOCX)", type=["pdf", "docx"])

    if uploaded_file is not None:
        if st.button("Analyser le CV"):
            with st.spinner("Analyse du CV en cours..."):
                try:
                    resp = _call_backend(uploaded_file)
                    if resp.status_code == 200:
                        st.session_state["cv_data"] = resp.json()
                        st.success("Analyse terminée. Allez sur la page Résultat.")
                    else:
                        st.error(f"Erreur backend: {resp.status_code} - {resp.text}")
                except Exception:
                    st.error("Une erreur est survenue lors de l’appel au backend.")

elif page == "Résultat":
    st.subheader("Résultat")

    data = st.session_state.get("cv_data") or {}
    if not data:
        st.info("Aucun résultat. Veuillez d’abord analyser un CV dans la page Upload.")
    else:
        first_name = st.text_input("Prénom", value=data.get("first_name", ""))
        last_name = st.text_input("Nom", value=data.get("last_name", ""))
        email = st.text_input("Email", value=data.get("email", ""))
        phone = st.text_input("Téléphone", value=data.get("phone", ""))
        degree = st.text_input("Diplôme", value=data.get("degree", ""))

        final_data = {
            "first_name": first_name,
            "last_name": last_name,
            "email": email,
            "phone": phone,
            "degree": degree,
        }

        json_str = json.dumps(final_data, ensure_ascii=False, indent=2)
        st.download_button(
            "Télécharger en JSON",
            data=json_str,
            file_name="cv_data.json",
            mime="application/json",
        )
