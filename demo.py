import streamlit as st
import requests

API_URL = "http://127.0.0.1:8000/ask"

st.set_page_config(page_title="Aviation AI Copilot", layout="centered")

st.title("✈️ Aviation Maintenance AI Copilot")
st.caption(
    "Safety-critical demo UI. "
    "All decisions are enforced server-side by deterministic guardrails."
)

st.divider()

question = st.text_input(
    "Ask a maintenance question",
    placeholder="e.g. How do I inspect hydraulic lines on an A320?"
)

if question:
    with st.spinner("Querying certified maintenance data..."):
        try:
            response = requests.post(
                API_URL,
                params={"question": question},
                timeout=60,
            ).json()
        except Exception as e:
            st.error(f"API error: {e}")
            st.stop()

    st.divider()

    # -------------------------
    # Handle refusal vs answer
    # -------------------------
    if response["status"] == "REFUSED":
        st.error("❌ Unable to answer safely")
        st.markdown(f"**Reason:** `{response['reason']}`")

        with st.expander("Decision Trace"):
            st.json(response.get("trace", {}))

    else:
        st.success("✅ Answered safely")

        st.markdown("### 🛠 Recommended Actions")
        st.write(response["answer"])

        st.markdown("### 📚 Citations")
        st.json(response.get("citations", []))

        st.markdown("### 🔍 Decision Trace")
        st.json(response.get("trace", {}))

        st.markdown(f"**Confidence:** {response.get('confidence', 'N/A')}")

st.divider()
st.caption("Demo UI only. Not certified for operational aircraft use.")
