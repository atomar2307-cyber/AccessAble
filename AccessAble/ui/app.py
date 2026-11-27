import streamlit as st
from pathlib import Path
from datetime import datetime
import html
import plotly.graph_objects as go
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))
from AccessAble.engine import InferenceEngine
from AccessAble.db.storage import Storage
from AccessAble.report.generator import generate_pdf_report

st.set_page_config(page_title="AccessAble | Accessibility Assessment", page_icon="♿", layout="wide")
BASE_DIR = Path(__file__).resolve().parent.parent
RULES_PATH = BASE_DIR / "rules.json"
ASSETS_DIR = BASE_DIR / "assets"
engine = InferenceEngine(str(RULES_PATH))
storage = Storage()

DOMAIN_FACTS = {
    "Mobility": ["mobility.ramp_available", "mobility.elevator_missing"],
    "Visual": ["visual.contrast_good", "visual.lighting_insufficient"],
    "Hearing": ["hearing.sound_amplification", "hearing.sign_language_interpreter"],
    "Cognitive": ["cognitive.signs_clear", "cognitive.instructions_simple"],
    "Emergency": ["emergency.shelter_provided", "emergency.exit_sign_lit"],
    "Digital": ["digital.web_accessible", "digital.alternative_text"],
}
COLORS = {"Mobility":"#38BDF8", "Visual":"#A78BFA", "Hearing":"#FBBF24", "Cognitive":"#FB923C", "Emergency":"#FB7185", "Digital":"#34D399"}
RECOMMENDATIONS = {
    "Mobility": ["Provide ramps where needed", "Ensure elevators are operational"],
    "Visual": ["Improve text/background contrast", "Improve lighting levels"],
    "Hearing": ["Provide sound amplification where required", "Offer sign-language interpretation"],
    "Cognitive": ["Use clear signage", "Keep instructions simple and consistent"],
    "Emergency": ["Clearly identify shelter locations", "Ensure exit signs are illuminated"],
    "Digital": ["Make web content accessible", "Add alternative text to meaningful images"],
}

DEFAULTS = {"page":"Dashboard", "pdf_bytes":None, "final_facts_dict":None, "fired":[], "timestamp":None, "inputs":None, "domain_statuses":None}
for key, value in DEFAULTS.items():
    if key not in st.session_state:
        st.session_state[key] = value

st.markdown("""
<style>
:root{--bg:#0B1224;--side:#111D35;--panel:#172640;--panel2:#1D304D;--border:#2B4264;--text:#F3F7FF;--muted:#A8B8D0;--teal:#20C7B5}
.stApp{background:var(--bg);color:var(--text)}
[data-testid="stHeader"]{background:rgba(11,18,36,.92)}
.block-container{max-width:1500px;padding-top:1.6rem;padding-bottom:3rem}
[data-testid="stSidebar"]{background:var(--side);border-right:1px solid var(--border)}
[data-testid="stSidebar"] *{color:#E2EAF7}
h1,h2,h3,h4,p,label{color:var(--text)}
h1{font-weight:800!important;letter-spacing:-.6px}
div[data-testid="stMetric"]{background:linear-gradient(145deg,#1D3151,#172640);border:1px solid var(--border);border-radius:15px;padding:17px;box-shadow:0 8px 22px #0003}
[data-testid="stMetricLabel"]{color:#B8C8DF!important}[data-testid="stMetricValue"]{color:white!important}
.stButton>button,.stFormSubmitButton>button,.stDownloadButton>button{background:linear-gradient(100deg,#087F8C,#16B8A6);color:white!important;border:0;border-radius:10px;font-weight:700;min-height:2.7rem;padding:.55rem 1.15rem}
.stButton>button:hover,.stFormSubmitButton>button:hover,.stDownloadButton>button:hover{background:#0D9488;border:0}
div[data-baseweb="select"]>div{background:#203653;border-color:#3B5475;border-radius:9px}
[data-testid="stExpander"]{background:#172640;border:1px solid var(--border);border-radius:12px}
hr{border-color:var(--border)}
[data-testid="stVerticalBlockBorderWrapper"]{background:linear-gradient(145deg,#1B2D49,#15243B);border:1px solid var(--border);border-radius:16px}
.eyebrow{color:#65D9CF;text-transform:uppercase;letter-spacing:1.7px;font-size:.72rem;font-weight:800}
.hero-panel{background:radial-gradient(circle at 85% 25%,#288cf044,transparent 32%),linear-gradient(120deg,#1A3154,#14243E 65%,#123D52);border:1px solid #315477;border-radius:20px;padding:28px;min-height:220px;box-shadow:0 14px 35px #0003}
.hero-panel h2{font-size:2rem;margin:.45rem 0}.hero-panel p{color:#C1D2E8;max-width:650px}
.domain-tile{background:linear-gradient(145deg,#203653,#172640);border:1px solid #304967;border-radius:15px;padding:17px;min-height:120px;margin-bottom:10px}
.domain-dot{display:inline-block;width:9px;height:9px;border-radius:50%;margin-right:8px}
.status-good{color:#34D399;font-weight:800}.status-bad{color:#FB7185;font-weight:800}.status-unknown{color:#FBBF24;font-weight:800}
.info-note{color:#A8B8D0;font-size:.88rem}.recommendation{background:#1B2D49;border:1px solid #304967;border-left:4px solid #20C7B5;border-radius:11px;padding:13px 16px;margin:8px 0;color:#E8F0FC}
</style>
""", unsafe_allow_html=True)


def normalize_status(value):
    if isinstance(value, dict):
        value = value.get("value", value.get("status", value))
    if hasattr(value, "value"):
        value = value.value
    if isinstance(value, bool):
        return "True" if value else "False"
    value = str(value).strip().lower()
    if value in {"true", "1", "yes", "accessible"}:
        return "True"
    if value in {"false", "0", "no", "inaccessible"}:
        return "False"
    return "Unknown"


def get_domain_statuses(facts):
    # Only display a domain conclusion if the inference engine actually returned one.
    return {domain: normalize_status(facts[f"{domain.lower()}.accessible"]) if f"{domain.lower()}.accessible" in facts else "Unknown" for domain in DOMAIN_FACTS}


def get_assessments():
    try:
        return storage.list_assessments() or []
    except Exception:
        return []


def render_domain_card(domain, status):
    status_css = {"True":"status-good", "False":"status-bad", "Unknown":"status-unknown"}.get(status, "status-unknown")
    st.markdown(f"<div class='domain-tile'><div style='margin-bottom:13px'><span class='domain-dot' style='background:{COLORS[domain]}'></span><strong>{html.escape(domain)}</strong></div><div class='{status_css}' style='font-size:1.08rem'>{html.escape(status)}</div><div class='info-note'>Accessibility conclusion</div></div>", unsafe_allow_html=True)


def render_sidebar():
    with st.sidebar:
        st.markdown("""
<div style="
    font-size:30px;
    font-weight:800;
    color:#FFFFFF;
    padding:10px 0 20px 0;
">
    ♿ Access<span style="color:#20C7B5;">Able</span>
</div>
<div style="
    color:#94A3B8;
    font-size:11px;
    letter-spacing:2px;
    margin-bottom:20px;
">
    ACCESSIBILITY INTELLIGENCE
</div>
""", unsafe_allow_html=True)
        st.divider()
        pages = ["Dashboard", "Assessment", "History", "About"]
        st.session_state.page = st.radio("WORKSPACE", pages, index=pages.index(st.session_state.page) if st.session_state.page in pages else 0)
        st.divider()
        st.caption("Evaluate environments across six accessibility domains.")


def render_dashboard():
    assessments = get_assessments()
    statuses = st.session_state.domain_statuses or {
    domain: "Unknown" for domain in DOMAIN_FACTS
    }
    gaps = sum(value == "False" for value in statuses.values()) if statuses else "—"
    st.markdown('<div class="eyebrow">ACCESSIBILITY INTELLIGENCE</div>', unsafe_allow_html=True)
    st.title("Dashboard")
    st.caption("A clear overview of accessibility assessments and identified gaps.")
    hero, coverage = st.columns([1.65, 1])
    with hero:
        st.markdown("<div class='hero-panel'><div class='eyebrow'>WELCOME TO ACCESSABLE</div><h2>Build spaces that work for everyone.</h2><p>Assess mobility, visual, hearing, cognitive, emergency and digital accessibility through an explainable rule-based expert system.</p></div>", unsafe_allow_html=True)
        if st.button("＋  Start New Assessment"):
            st.session_state.page = "Assessment"
            st.rerun()
    with coverage:
        with st.container(border=True):
            st.markdown('<div class="eyebrow">ASSESSMENT COVERAGE</div>', unsafe_allow_html=True)
            st.subheader("Six accessibility domains")
            for domain, color in COLORS.items():
                st.markdown(f"<div style='padding:7px 0;color:#E6EEF9'><span class='domain-dot' style='background:{color}'></span>{domain}</div>", unsafe_allow_html=True)
    st.write("")
    c1,c2,c3,c4 = st.columns(4)
    c1.metric("Domains covered", "6")
    c2.metric("Saved assessments", len(assessments))
    c3.metric("Gaps in latest assessment", gaps)
    c4.metric("PDF report", "Ready" if st.session_state.pdf_bytes else "Not generated")
    left,right = st.columns([1.45,1])
    with left:
        with st.container(border=True):
            st.subheader("Accessibility domains")
            st.caption("Latest conclusions from the current session.")
            if statuses:
                cols = st.columns(3)
                for i, domain in enumerate(DOMAIN_FACTS):
                    with cols[i % 3]:
                        render_domain_card(domain, statuses.get(domain,"Unknown"))
            else:
                st.info("No assessment results in this session yet. Start an assessment to populate this dashboard.")
    with right:
        with st.container(border=True):
            st.subheader("How AccessAble works")
            st.markdown("1. **Collect facts** across six domains.\n2. **Apply rules** using forward chaining.\n3. **Explain outcomes** through fired rules.\n4. **Generate recommendations** and a PDF report.")
            st.caption("No fabricated scores or metrics are displayed.")
    if statuses:
        with st.container(border=True):
            st.subheader("Latest assessment overview")
            names = list(statuses)
            values = [1 if statuses[n] == "True" else (-1 if statuses[n] == "False" else 0) for n in names]
            fig = go.Figure(go.Bar(x=names, y=values, marker_color=[
"#22C55E" if value > 0
    else "#F43F5E" if value < 0
    else "#94A3B8"
    for value in values
], text=[statuses[n] for n in names], textposition="outside"))
            fig.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", font=dict(color="#DCE7F7"), height=300, margin=dict(l=15, r=15, t=20, b=15), yaxis=dict(range=[-1.3, 1.2], tickvals=[-1, 1], ticktext=["Gap", "Accessible"], gridcolor="#2B4264")
)
            st.plotly_chart(fig,width="stretch")


def render_assessment():
    st.markdown('<div class="eyebrow">ACCESSIBILITY EVALUATION</div>', unsafe_allow_html=True)
    st.title("New Assessment")
    st.caption("Choose True, False or Unknown for each feature. Use Unknown when information is unavailable.")
    descriptions = {"Mobility":"Physical movement, ramps and elevators.","Visual":"Visual contrast and lighting conditions.","Hearing":"Sound amplification and sign-language support.","Cognitive":"Clarity of signs and instructions.","Emergency":"Shelter provision and illuminated exit signs.","Digital":"Website accessibility and alternative text."}
    with st.form("assessment_form", clear_on_submit=False):
        inputs = {}
        domains = list(DOMAIN_FACTS.items())
        for start in range(0,len(domains),2):
            cols = st.columns(2)
            for col,(domain,facts) in zip(cols,domains[start:start+2]):
                with col:
                    with st.container(border=True):
                        st.markdown(f"<div style='font-size:1.08rem;font-weight:800;color:{COLORS[domain]}'>{domain}</div><div class='info-note'>{descriptions[domain]}</div>",unsafe_allow_html=True)
                        for fact in facts:
                            label = fact.split(".")[-1].replace("_"," ").capitalize()
                            inputs[fact] = st.selectbox(label,["Unknown","True","False"],index=0,key=f"assessment_{fact}")
        submitted = st.form_submit_button("Run Assessment",width="stretch")
    if submitted:
        try:
            with st.spinner("Running the accessibility inference engine..."):
                final_facts,fired = engine.run(inputs)
                facts_dict = final_facts.to_dict()
                timestamp = datetime.now().isoformat(timespec="seconds")
                statuses = get_domain_statuses(facts_dict)
                storage.save_assessment(timestamp,inputs,facts_dict,fired)
                st.session_state.final_facts_dict = facts_dict
                st.session_state.fired = fired
                st.session_state.timestamp = timestamp
                st.session_state.inputs = inputs
                st.session_state.domain_statuses = statuses
                try:
                    st.session_state.pdf_bytes = generate_pdf_report(timestamp,inputs,final_facts,fired)
                except Exception as pdf_error:
                    st.session_state.pdf_bytes = None
                    st.warning(f"Assessment completed, but PDF generation failed: {pdf_error}")
            st.success("Assessment completed.")
        except Exception as error:
            st.error("Assessment could not be completed. Error details:")
            st.exception(error)
    statuses = st.session_state.domain_statuses
    if statuses:
        st.divider()
        st.subheader("Assessment Results")
        failed = [d for d,v in statuses.items() if v == "False"]
        passed = [d for d,v in statuses.items() if v == "True"]
        unknown = [d for d,v in statuses.items() if v == "Unknown"]
        if failed:
            st.error("Accessibility gaps identified in: " + ", ".join(failed))
        elif unknown:
            st.warning("Some domain conclusions are unknown. Check the inputs or rule coverage.")
        else:
            st.success("The inference engine marked all six domains accessible.")
        a,b,c = st.columns(3)
        a.metric("Accessible domains",len(passed)); b.metric("Gaps identified",len(failed)); c.metric("Unknown conclusions",len(unknown))
        result_cols = st.columns(3)
        for i,(domain,status) in enumerate(statuses.items()):
            with result_cols[i%3]:
                render_domain_card(domain,status)
        st.subheader("Fired Rules")
    st.caption("How the inference engine reached its conclusions")

    if st.session_state.fired:
        for rule in st.session_state.fired:
            rule_id = rule.get("id", "Rule")
            priority = rule.get("priority", "Low")
            matched = rule.get("matched", {})
            added = rule.get("added", {})

            if added:
                first_key = next(iter(added))
                domain = first_key.split(".")[0]
                rule_name = (
                    "Overall Accessibility Rule"
                    if domain == "accessibility"
                    else f"{domain.title()} Accessibility Rule"
                )
            else:
                rule_name = "Accessibility Assessment Rule"

            with st.expander(f"{rule_name} | {priority} Priority"):
                st.caption(f"Rule ID: {rule_id}")

                st.markdown("**CONDITION (IF)**")
                for key, value in matched.items():
                    label = key.split(".")[-1].replace("_", " ").capitalize()
                    st.write(f"{label}: {value}")

                st.markdown("**CONCLUSION (THEN)**")
                for key, value in added.items():
                    label = key.replace(".", " ").replace("_", " ").title()
                    st.success(f"{label}: {value}")

                st.markdown(f"**PRIORITY:** {priority}")

    else:
        st.info("No rules fired for the submitted facts.")
    st.subheader("Domain accessibility chart")
    st.caption("Accessibility status across six assessment domains")
    names = list(statuses)
    values = [1 if statuses[n] == "True" else (-1 if statuses[n] == "False" else 0) for n in names]
    fig = go.Figure(go.Bar(x=names,y=values,marker_color=[
    "#22C55E" if value > 0
    else "#F43F5E" if value < 0
    else "#94A3B8"
    for value in values
]))
    fig.update_layout(paper_bgcolor="rgba(0,0,0,0)",plot_bgcolor="rgba(0,0,0,0)",font=dict(color="#DCE7F7"),height=300,margin=dict(l=15,r=15,t=15,b=15),yaxis=dict(tickmode="array", tickvals=[-1, 1], ticktext=["Gap", "Accessible"],gridcolor="#2B4264"))
    st.plotly_chart(fig,width="stretch")
    st.subheader("Recommendations")
    if failed:
        for domain in failed:
            for recommendation in RECOMMENDATIONS.get(domain,[]):
                st.markdown(f"<div class='recommendation'><strong style='color:{COLORS[domain]}'>{domain}</strong><div>{html.escape(recommendation)}</div></div>",unsafe_allow_html=True)
    else:
        st.info("No domain was explicitly marked inaccessible by the inference engine.")
    if st.session_state.pdf_bytes:
        st.download_button("Download PDF Report",data=st.session_state.pdf_bytes,file_name="AccessAble_Assessment_Report.pdf",mime="application/pdf")
    st.caption(f"Assessment timestamp: {st.session_state.timestamp}")


def render_history():
    st.markdown('<div class="eyebrow">SAVED RECORDS</div>',unsafe_allow_html=True)
    st.title("Assessment History")
    assessments = get_assessments()
    if not assessments:
        st.info("No saved assessments found yet.")
        return
    st.metric("Total saved assessments",len(assessments))
    for item in reversed(assessments):
        with st.expander(f"Assessment #{item.get('id','—')} · {item.get('timestamp','Timestamp unavailable')}"):
            st.markdown("**Input facts**")
            st.json(item.get("data",{}))
            st.markdown("**Inferred results**")
            st.json(item.get("results",{}))


def render_about():
    st.markdown('<div class="eyebrow">ABOUT THE SYSTEM</div>',unsafe_allow_html=True)
    st.title("About AccessAble")
    st.markdown("<div class='hero-panel'><div class='eyebrow'>INTELLIGENT ACCESSIBILITY ASSESSMENT</div><h2>Accessibility should include everyone.</h2><p>AccessAble is a rule-based expert system designed to assess a location across six accessibility domains and highlight potential gaps.</p></div>",unsafe_allow_html=True)
    st.subheader("The six domains")
    cols = st.columns(3)
    for i,(domain,desc) in enumerate([("Mobility","Ramps, elevators and physical movement."),("Visual","Contrast and lighting."),("Hearing","Sound amplification and sign-language support."),("Cognitive","Clear signs and simple instructions."),("Emergency","Shelter provision and exit signage."),("Digital","Web accessibility and alternative text.")]):
        with cols[i%3]:
            with st.container(border=True):
                st.markdown(f"<strong style='color:{COLORS[domain]}'>{domain}</strong><p class='info-note'>{desc}</p>",unsafe_allow_html=True)
    st.subheader("How it works")
    st.markdown("1. Users provide facts through the assessment form.\n2. The inference engine applies the project's IF–THEN rules using forward chaining.\n3. The system displays inferred results and fired-rule explanations.\n4. Assessment records are stored locally and a PDF report can be generated.")


def main():
    render_sidebar()
    page = st.session_state.page
    if page == "Dashboard":
        render_dashboard()
    elif page == "Assessment":
        render_assessment()
    elif page == "History":
        render_history()
    else:
        render_about()

if __name__ == "__main__":
    main()
