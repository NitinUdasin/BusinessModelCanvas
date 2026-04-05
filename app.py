import os

import streamlit as st
from dotenv import load_dotenv

from graph import create_bmc_graph

load_dotenv()

st.set_page_config(
    page_title="Business Model Canvas Generator",
    page_icon="📊",
    layout="centered",
)

st.title("📊 Business Model Canvas Generator")
st.markdown(
    "Enter a company name and get a one-slide PowerPoint Business Model Canvas, "
    "powered by Tavily search and Claude."
)

# ── env checks ────────────────────────────────────────────────────────────
missing = [k for k in ("ANTHROPIC_API_KEY", "TAVILY_API_KEY") if not os.environ.get(k)]
if missing:
    st.error(f"Missing environment variables: {', '.join(missing)}. Add them to your `.env` file.")
    st.stop()

# ── input ─────────────────────────────────────────────────────────────────
company_name = st.text_input(
    "Company Name",
    placeholder="e.g. Apple, Tesla, Airbnb, Netflix",
)

if st.button("Generate BMC", type="primary", disabled=not company_name.strip()):
    graph = create_bmc_graph()
    ppt_bytes = None
    bmc_data = {}

    with st.status("Generating Business Model Canvas…", expanded=True) as status:
        try:
            for event in graph.stream({"company_name": company_name.strip()}):
                for node_name, output in event.items():
                    if node_name.startswith("__"):
                        continue
                    if node_name == "research":
                        st.write("✅ Company research complete")
                    elif node_name == "extract_bmc":
                        st.write("✅ Business model data extracted")
                        bmc_data = output.get("bmc_data", {})
                    elif node_name == "generate_ppt":
                        st.write("✅ PowerPoint presentation created")
                        ppt_bytes = output.get("ppt_bytes")

            status.update(label="Done!", state="complete")

        except Exception as exc:
            status.update(label="Error", state="error")
            st.error(str(exc))
            st.stop()

    # ── results ───────────────────────────────────────────────────────────
    if ppt_bytes:
        st.success("Your Business Model Canvas is ready!")

        st.download_button(
            label="⬇️ Download PowerPoint (.pptx)",
            data=ppt_bytes,
            file_name=f"{company_name.strip().replace(' ', '_')}_BMC.pptx",
            mime="application/vnd.openxmlformats-officedocument.presentationml.presentation",
        )

    if bmc_data:
        with st.expander("Preview extracted BMC data"):
            left_keys = [
                "value_propositions",
                "customer_segments",
                "revenue_streams",
                "key_activities",
                "key_resources",
            ]
            right_keys = [
                "key_partners",
                "channels",
                "customer_relationships",
                "cost_structure",
            ]
            col1, col2 = st.columns(2)
            for col, keys in ((col1, left_keys), (col2, right_keys)):
                with col:
                    for k in keys:
                        if k in bmc_data:
                            st.markdown(f"**{k.replace('_', ' ').title()}**")
                            for item in bmc_data[k]:
                                st.markdown(f"- {item}")
