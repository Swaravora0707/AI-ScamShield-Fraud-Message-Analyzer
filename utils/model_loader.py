import joblib
import shap
import streamlit as st

@st.cache_resource
def load_models_and_explainer():
    # Load trained LinearSVC model and TF-IDF vectorizer using joblib
    model = joblib.load("models/best_svm_model.pkl")
    vectorizer = joblib.load("models/tfidf_vectorizer.pkl")

    # Create SHAP LinearExplainer using an empty message as background baseline
    background = vectorizer.transform([""])
    explainer = shap.LinearExplainer(model, background)

    return model, vectorizer, explainer

