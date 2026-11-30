"""Local interactive research demo."""
import json
import os
import httpx
import streamlit as st

BASE = os.environ.get("TUTOR_API_URL", "http://localhost:8000")
st.title("Adaptive Programming Tutor")
st.caption("Research prototype. Use synthetic sessions only. Do not enter personal information.")


def request(method, path, **kwargs):
    try:
        response = httpx.request(method, BASE + path, timeout=25, **kwargs)
        response.raise_for_status()
        return response.json()
    except (httpx.HTTPError, ValueError):
        st.error("Request failed. Check the local API and submitted values.")
        st.stop()


if "session" not in st.session_state or st.button("New learner session"):
    st.session_state.session = request("POST", "/sessions")["session_id"]
    st.session_state.guidance = {}
key = st.session_state.session
catalog = {e["key"]: e for e in request("GET", "/exercises")}
exercise = st.selectbox("Exercise", list(catalog), format_func=lambda k: catalog[k]["prompt"])
cases = request("GET", f"/exercises/{exercise}/cases")["inputs"]
st.write("Predict the output for each input:")
st.json(cases)
if st.button("Request guidance"):
    st.session_state.guidance[exercise] = request("GET", f"/sessions/{key}/guidance/{exercise}")
guidance = st.session_state.guidance.get(exercise)
if guidance:
    st.info(guidance["message"])
with st.form("assessment"):
    raw = st.text_area("Outputs as a JSON array", key=f"outputs-{exercise}")
    assisted = st.checkbox("I used assistance", value=bool(guidance), key=f"assisted-{exercise}")
    submitted = st.form_submit_button("Evaluate")
if submitted:
    try:
        outputs = json.loads(raw)
        if not isinstance(outputs, list):
            raise ValueError()
    except ValueError:
        st.error("Enter a valid JSON array.")
    else:
        result = request("POST", f"/sessions/{key}/assessment/{exercise}",
                         json={"outputs": outputs, "assisted": assisted})
        st.write(f"Passed {result['passed']} of {result['total']} cases")
        st.metric("Estimated mastery (unvalidated)", f"{result['state']['mastery']:.1%}")
        st.write(result["case_passed"])
