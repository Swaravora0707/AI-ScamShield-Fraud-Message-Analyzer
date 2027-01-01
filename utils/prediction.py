import re
import numpy as np
from utils.model_loader import load_models_and_explainer

def predict_sms(raw_sms):
    # 1. Load cached SVM model, TF-IDF vectorizer, and SHAP explainer
    svm_model, tfidf_vectorizer, explainer = load_models_and_explainer()

    # 2. Preprocess text (same cleaning as Colab training)
    clean_sms = re.sub(r'[^\w\s]', ' ', raw_sms.lower())

    # 3. Convert text into TF-IDF numerical features
    features = tfidf_vectorizer.transform([clean_sms])

    # 4. Predict SMS class using UCI-trained Linear SVM
    prediction = svm_model.predict(features)[0]
    if str(prediction).lower() in ["1", "spam", "scam", "true"]:
        label = "SCAM"
    else:
        label = "SAFE"

    # 5. Verify SVM classes orientation so positive margin always indicates SCAM
    decision = float(svm_model.decision_function(features)[0])
    if len(svm_model.classes_) > 1 and str(svm_model.classes_[1]).lower() not in ["1", "spam", "scam", "true"]:
        decision = -decision

    # 6. Calculate calibrated Risk Score and Risk Level from SVM margin
    confidence_index = 1 / (1 + np.exp(-decision * 1.35))
    raw_score = int(confidence_index * 100)

    if label == "SAFE":
        risk_score = min(max(raw_score, 5), 35)
        risk_level = "Low Risk"
    else:
        risk_score = min(max(raw_score, 55), 99)
        if risk_score >= 82:
            risk_level = "High Risk"
        else:
            risk_level = "Moderate Risk"

    # 7. Extract top SHAP words
    trigger_words = []
    safe_words = []
    shap_details = []

    shap_values = explainer.shap_values(features)[0]
    words = tfidf_vectorizer.get_feature_names_out()

    if label == "SCAM":
        for index in features.nonzero()[1]:
            value = float(shap_values[index])
            word = words[index]

            if value > 0.01 and not word.isdigit():
                shap_details.append((word, round(value, 3)))

        shap_details.sort(key=lambda x: x[1], reverse=True)
        shap_details = shap_details[:5]
        trigger_words = [word for word, value in shap_details]
    else:
        for index in features.nonzero()[1]:
            value = float(shap_values[index])
            word = words[index]

            if value < -0.01 and not word.isdigit():
                shap_details.append((word, round(value, 3)))

        shap_details.sort(key=lambda x: x[1])
        shap_details = shap_details[:5]
        safe_words = [word for word, value in shap_details]

    # 8. Return final prediction and SHAP explanation
    return {
        "label": label,
        "risk_score": risk_score,
        "risk_level": risk_level,
        "trigger_words": trigger_words,
        "safe_words": safe_words,
        "shap_details": shap_details
    }
