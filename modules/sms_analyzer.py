import streamlit as st
from modules.settings_page import render_theme_header
from utils.prediction import predict_sms
from database.db_manager import save_scan

# Render the page breadcrumb and main header
def render_sms_analyzer():
    render_theme_header(
        "Home / **SMS Analyzer**",
        ":material/manage_search: SMS Analyzer "
    )
    st.write("")

    # Initialize session state to store and manage the SMS input text
    if "sms_text" not in st.session_state:
        st.session_state.sms_text = ""

    # Callback function to clear the text area when 'Clear Text' is clicked
    def clear_text():
        st.session_state.sms_text = ""

    # Divide the screen into two columns: Left (Input) and Right (Output)
    left_col, right_col = st.columns([1, 1.15])

    # LEFT COLUMN SMS Input Box & Action Buttons
    with left_col:
        with st.container(border=True):
            st.subheader("Input Suspicious SMS", anchor=False)
            st.caption("Paste any SMS text below to check if it is safe or a scam")

            sms_input = st.text_area("Enter SMS text:", key="sms_text", height=180, placeholder="")
            st.caption(f"{len(sms_input)} characters")

            analyze_btn = st.button("Analyze Message", icon=":material/search:", type="primary", use_container_width=True)
            st.button("Clear Text", icon=":material/refresh:", on_click=clear_text, use_container_width=True)

    # RIGHT COLUMN AI Prediction Result & Explainability
    with right_col:
        with st.container(border=True):
            st.subheader("AI Risk Analysis & Explanation", anchor=False)

            if analyze_btn:
                if sms_input.strip() == "":
                    st.warning("Please enter an SMS message first.", icon=":material/warning:")
                else:
                    result = predict_sms(sms_input)
                    label = result["label"]
                    score = result["risk_score"]
                    level = result["risk_level"]
                    risky_words = result["trigger_words"]
                    safe_words = result.get("safe_words", [])
                    shap_items = result.get("shap_details", [])

                    # Prepare metadata columns and save the analysis record to SQLite
                    active_words = risky_words if label == "SCAM" else safe_words
                    keywords_str = ", ".join(active_words) if active_words else "None"
                    confidence_val = round(score / 100.0, 2)


                    if label == "SCAM":
                        if risky_words:
                            exp_text = f"Scam words found ({keywords_str}) that show fake offers or urgency."
                        else:
                            exp_text = "Suspicious scam pattern found by the AI model."
                        tip_text = "Do not click links, call unknown numbers, or share your OTP."
                    else:
                        exp_text = "Normal message with no spam or scam signs."
                        tip_text = "Message looks safe, but never share your OTP or PIN."

                    save_scan(sms_input, label, score, confidence_val, keywords_str, exp_text, tip_text)

                    # Display prediction status banner and risk progress bar
                    if label == "SCAM":
                        st.error(f"**SCAM DETECTED — {score}% Risk Score ({level})**", icon=":material/gpp_maybe:")
                    else:
                        st.success(f"**SAFE MESSAGE — {score}% Risk Score ({level})**", icon=":material/verified_user:")

                    st.progress(score)
                    st.caption(f"{score}% Risk Probability ({level})")
                    st.divider()

                    # Highlight important SHAP words in Red (SCAM) or Green (SAFE)
                    if label == "SCAM":
                        st.markdown("**Highlighted Risky Words in Message**")
                    else:
                        st.markdown("**Highlighted Safe Words in Message**")

                    final_message = []
                    for word in sms_input.split():
                        clean_word = word.lower().strip(".,!?")
                        if label == "SCAM" and clean_word in risky_words:
                            final_message.append(f":red-background[:red[**{word}**]]")
                        elif label == "SAFE" and clean_word in safe_words:
                            final_message.append(f":green-background[:green[**{word}**]]")
                        else:
                            final_message.append(word)

                    with st.container(border=True):
                        st.markdown(" ".join(final_message))

                    # Display explainability reasons behind the model's decision
                    if label == "SCAM":
                        st.markdown("**Why is this message risky?**")
                        if len(shap_items) > 0:
                            shap_str = ", ".join([f"'{w}'" for w, val in shap_items])
                            st.markdown(f"* **SHAP Scam Words (SHAP):** {shap_str} — These words pushed the result toward SCAM.")
                        elif len(risky_words) > 0:
                            words_text = ", ".join([f"'{w}'" for w in risky_words])
                            st.markdown(f"* **{words_text}** — Uses fake prizes or urgent warnings to trick you.")
                        st.markdown("* **Unknown Action** — Asks you to call unknown numbers or open unsafe links.")
                        st.markdown("* **Fake Urgency** — Pushes you to act fast without checking first.")
                    else:
                        st.markdown("**Why is this message safe?**")
                        if len(shap_items) > 0:
                            shap_str = ", ".join([f"'{w}'" for w, val in shap_items])
                            st.markdown(f"* **SHAP Safe Words (SHAP):** {shap_str} — These normal words pushed the result toward SAFE.")
                        st.markdown("* **Safe Content** — No scam words or fake offers were found in this message.")

                    # Display actionable safety tips for the user
                    with st.container(border=True):
                        st.markdown("**:material/shield: Recommended Safety Actions**")
                        if label == "SCAM":
                            st.markdown("* Do not call the number or reply with any claim code.")
                            st.markdown("* Banks never offer free cash prizes through SMS.")
                            st.markdown("* Delete this message right away and block the sender.")
                        else:
                            st.markdown("* This message looks safe and normal.")
                            st.markdown("* Never share your OTP, PIN, or password with anyone.")
            else:
                st.info("Enter an SMS on the left and click **Analyze Message** to see results.", icon=":material/info:")
