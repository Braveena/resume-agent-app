import streamlit as st
import pandas as pd
import asyncio
import nest_asyncio
import fitz, docx
from PIL import Image

from app.agent import assess_resume_agentic


# Load the logo image
image = Image.open('assets/site_image.jpg')

# Header
col1, col2 = st.columns([1, 5])
with col1:
    st.image(image, width=80)
with col2:
    st.title("Recruiter Resume Assessor")

# --- Job Description Input ---
st.markdown("Step I: Paste Job Description here")
job_description = st.text_area("Step I: Paste Job Description here", height=200)

# --- Default categories and weights ---
CATEGORIES = [
    "Experience",
    "Skills",
    "Education",
    "Projects / Portfolio",
    "Leadership & Management",
    "Problem-Solving & Impact",
    "Cultural Fit / Values Alignment",
    "Communication & Presentation",
    "Adaptability / Learning Agility"
]

CATEGORY_WEIGHTS = {
    "Experience": 0.35,
    "Skills": 0.20,
    "Education": 0.10,
    "Projects / Portfolio": 0.10,
    "Leadership & Management": 0.05,
    "Problem-Solving & Impact": 0.05,
    "Cultural Fit / Values Alignment": 0.05,
    "Communication & Presentation": 0.05,
    "Adaptability / Learning Agility": 0.05
}

# --- Show editable table for user ---
st.markdown("Step II: Edit the Categories & Weights as required")

# Prepare dataframe
df_categories = pd.DataFrame({
    "Category": CATEGORIES,
    "Weight": [CATEGORY_WEIGHTS.get(cat, 0) for cat in CATEGORIES]
})

# Wrap table in a container with limited width using CSS
with st.container():
    st.markdown(
        """
        <style>
        /* Center the container */
        .data-editor-container {
            display: flex;
            justify-content: center;
        }

        /* Limit the table width */
        div[data-testid="stDataEditor"] > div {
            max-width: 50%;   /* 50% of the page width */
        }
        </style>
        """,
        unsafe_allow_html=True
    )

    # Add a wrapper div to center the editor
    st.markdown('<div class="data-editor-container">', unsafe_allow_html=True)
    edited_df = st.data_editor(
        df_categories,
        num_rows="dynamic",
        hide_index=True,
        column_config={
            "Category": st.column_config.TextColumn("Category", width="medium"),
            "Weight": st.column_config.NumberColumn("Weight", width="small", format="%.2f")
        },
        key="category_editor"
    )
    st.markdown('</div>', unsafe_allow_html=True)


# --- Resume Upload ---
resume_file = st.file_uploader("Step III: Upload Resume (PDF or Word)", type=["pdf", "docx"])

# --- Process Resume ---
def extract_text(file):

    if file.type == "application/pdf":
        doc = fitz.open(stream=file.read(), filetype="pdf")
        return "\n".join(page.get_text() for page in doc)
    elif file.type == "application/vnd.openxmlformats-officedocument.wordprocessingml.document":
        doc = docx.Document(file)
        return "\n".join(p.text for p in doc.paragraphs)
    else:
        return ""

if st.button("Assess Resume") and resume_file and job_description:
    with st.spinner("Analyzing resume..."):
        resume_text = extract_text(resume_file)

        # Convert edited categories & weights to dict
        user_categories = {row["Category"]: float(row["Weight"]) for idx, row in edited_df.iterrows()}

        # Apply nest_asyncio for async agent
        nest_asyncio.apply()
        results = asyncio.run(assess_resume_agentic(
            job_description, resume_text,
            categories=user_categories  # pass categories & weights to backend
        ))

    st.success("Assessment Complete!")

    # Overall
    st.markdown("## Overall Assessment")
    st.metric(label="Overall Score", value=f"{results['Overall']['score']} / 10")

    # Candidate summary
    st.markdown("### Candidate Summary")
    st.info(results['Summary'])

    # Detailed Reasoning
    st.markdown("### Detailed Reasonings")
    category_keys = [k for k in results.keys() if k not in ("Overall", "Summary")]
    row_size = 3
    fixed_card_height = 250  # optional min-height

    for row_start in range(0, len(category_keys), row_size):
        row_categories = category_keys[row_start:row_start+row_size]
        cols = st.columns(row_size)

        for i in range(row_size):
            col = cols[i]
            if i < len(row_categories):
                category = row_categories[i]
                info = results.get(category, {"score": 0, "reasoning": ""})
                score = info.get("score", 0)
                color = "green" if score >= 8 else "orange" if score >= 5 else "red"
                reasoning = info.get("reasoning", "")

                card_html = f"""
                <div style="
                    border-radius:10px;
                    border:1px solid #ddd;
                    padding:15px;
                    box-shadow: 2px 2px 5px rgba(0,0,0,0.1);
                    display:flex;
                    flex-direction:column;
                    justify-content:flex-start;
                    min-height:{fixed_card_height}px;
                    background-color:#b1c3e0;
                    color:#111;
                    overflow-wrap: break-word;
                ">
                    <div style="font-size:16px; font-weight:bold; margin-bottom:8px;">
                        {category} - <span style='color:{color}'>{score}/10</span>
                    </div>
                    <div style="font-size:12px; color:#333;">
                        {reasoning}
                    </div>
                </div>
                """
                col.markdown(card_html, unsafe_allow_html=True)
            else:
                col.markdown("<div></div>", unsafe_allow_html=True)

        # Add spacing between rows
        st.markdown("<div style='margin-bottom:20px'></div>", unsafe_allow_html=True)
