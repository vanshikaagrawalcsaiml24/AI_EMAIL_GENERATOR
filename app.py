import os
from pathlib import Path
from io import BytesIO

import google.generativeai as genai
import streamlit as st
from dotenv import load_dotenv

# Try to import FPDF for PDF export
try:
    from fpdf import FPDF
    PDF_AVAILABLE = True
except ImportError:
    PDF_AVAILABLE = False
    FPDF = None

# Load environment variables
cwd_env = Path.cwd() / ".env"
script_env = Path(__file__).resolve().parent / ".env"
venv_env = Path(__file__).resolve().parent / "venv" / ".env"

if cwd_env.exists():
    load_dotenv(dotenv_path=cwd_env)
elif script_env.exists():
    load_dotenv(dotenv_path=script_env)
elif venv_env.exists():
    load_dotenv(dotenv_path=venv_env)
else:
    load_dotenv()

api_key = os.getenv("GOOGLE_API_KEY")
if not api_key:
    st.error(
        "Missing GOOGLE_API_KEY. Create a .env file with GOOGLE_API_KEY=your_key in the project root or same folder as app.py."
    )
    st.stop()

genai.configure(api_key=api_key)
model = genai.GenerativeModel("models/gemini-1.5-flash")

st.set_page_config(page_title="AI Email Generator Pro", page_icon="📧", layout="wide")

# Custom Black & Grey UI
st.markdown("""
<style>

.stApp {
    background-color: #0f0f0f;
    color: white;
}

.main-title {
    text-align: center;
    font-size: 45px;
    font-weight: bold;
    color: #f5f5f5;
    margin-bottom: 10px;
}

.sub-text {
    text-align: center;
    color: #9ca3af;
    margin-bottom: 30px;
    font-size: 18px;
}

label {
    color: #d1d5db !important;
    font-weight: 600;
}

.stSelectbox div[data-baseweb="select"] {
    background-color: #1f1f1f;
    border-radius: 10px;
    color: white;
    border: 1px solid #333333;
}

.stTextArea textarea {
    background-color: #1f1f1f;
    color: white;
    border-radius: 12px;
    border: 1px solid #333333;
    padding: 10px;
}

.stButton > button {
    width: 100%;
    background: linear-gradient(to right, #3a3a3a, #5a5a5a);
    color: white;
    border: none;
    padding: 14px;
    border-radius: 12px;
    font-size: 16px;
    font-weight: bold;
    transition: 0.3s;
}

.stButton > button:hover {
    background: linear-gradient(to right, #5a5a5a, #808080);
    transform: scale(1.02);
}

.generated-box {
    background-color: #1a1a1a;
    padding: 20px;
    border-radius: 15px;
    border: 1px solid #333333;
    margin-top: 20px;
    color: #f3f4f6;
}

section[data-testid="stSidebar"] {
    background-color: #161616;
}

section[data-testid="stSidebar"] * {
    color: white;
}

header {
    visibility: hidden;
}

footer {
    visibility: hidden;
}

.feature-card {
    background-color: #1f1f1f;
    padding: 15px;
    border-radius: 10px;
    border: 1px solid #333333;
    margin: 10px 0;
}

.stSlider {
    color: white;
}

</style>
""", unsafe_allow_html=True)

st.title("📧 AI Email Generator Pro 🚀")
st.markdown("*Advanced AI-powered email generation with professional features*")

# Sidebar Navigation
st.sidebar.title("🎯 Features")
feature = st.sidebar.radio(
    "Select Feature:",
    [
        "📝 Email Generator",
        "💬 Smart Reply",
        "🎨 Tone Analyzer",
        "📌 Subject Lines",
        "⚡ Real-Time Suggestions",
        "🎭 Templates Gallery",
        "✍️ Signature Generator",
        "🎚️ Formality Slider",
        "✏️ Rewrite Tools",
        "📄 Multiple Variants"
    ]
)

def generate_email(prompt, tone, email_type):
    """Generate email using Gemini"""
    final_prompt = f"""
Write a {tone} {email_type} email.

User requirements:
{prompt}

Include:
- Subject line
- Greeting
- Body
- Professional closing
"""
    response = model.generate_content(final_prompt)
    return response.text

def generate_reply(received_email):
    """Generate reply to received email"""
    prompt = f"""
The user received this email:
{received_email}

Generate 3 professional response options (numbered 1, 2, 3) with different tones.
Include subject lines for each.
"""
    response = model.generate_content(prompt)
    return response.text

def analyze_tone(email_text):
    """Analyze tone of email"""
    prompt = f"""
Analyze the tone of this email and suggest improvements:

{email_text}

Format:
1. Detected Tone: [tone]
2. Tone Score (1-10): [score]
3. Improvements:
   - [improvement 1]
   - [improvement 2]
   - [improvement 3]
4. Suggested Revision: [revised email]
"""
    response = model.generate_content(prompt)
    return response.text

def generate_subject_lines(topic):
    """Generate multiple subject line options"""
    prompt = f"""
Generate 5 professional subject line options for: {topic}

Format as numbered list with explanations for each.
"""
    response = model.generate_content(prompt)
    return response.text

def get_realtime_suggestions(email_draft):
    """Get real-time suggestions while typing"""
    prompt = f"""
Provide quick suggestions for this email draft:

{email_draft}

Format:
Grammar Fixes: [list]
Better Wording: [list]
Professional Phrases: [list]
Overall Score: [1-10]
"""
    response = model.generate_content(prompt)
    return response.text

def generate_signature(name, designation, email, company, linkedin="", phone=""):
    """Generate professional signature"""
    prompt = f"""
Create a professional email signature with:
Name: {name}
Designation: {designation}
Email: {email}
Company: {company}
LinkedIn: {linkedin if linkedin else "N/A"}
Phone: {phone if phone else "N/A"}

Make it formatted and elegant.
"""
    response = model.generate_content(prompt)
    return response.text

def rewrite_email(text, style):
    """Rewrite email in different styles"""
    prompt = f"""
Rewrite this email to be {style}:

{text}

Only provide the rewritten email, no explanations.
"""
    response = model.generate_content(prompt)
    return response.text

def generate_variants(text, num_variants=3):
    """Generate multiple email variants"""
    prompt = f"""
Generate {num_variants} different versions of this email:

{text}

Format:
VERSION 1: [version]
VERSION 2: [version]
VERSION 3: [version]

Make each distinct but professional.
"""
    response = model.generate_content(prompt)
    return response.text

def generate_pdf(content, filename="email"):
    """Generate PDF from email content"""
    if not PDF_AVAILABLE:
        return None
    
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Arial", size=11)
    
    # Add title
    pdf.set_font("Arial", "B", size=14)
    pdf.cell(0, 10, "Professional Email", ln=True, align="C")
    pdf.ln(5)
    
    # Add content
    pdf.set_font("Arial", size=11)
    pdf.multi_cell(0, 5, content)
    
    # Save to bytes
    pdf_bytes = pdf.output()
    return pdf_bytes

# Feature 1: Email Generator
if feature == "📝 Email Generator":
    st.markdown("### Generate Professional Emails")
    
    col1, col2 = st.columns(2)
    with col1:
        email_type = st.selectbox(
            "Email Type",
            ["Internship Request", "Leave Application", "Job Application", "Business Proposal", "Complaint Email", "Custom"]
        )
    with col2:
        tone = st.selectbox(
            "Tone",
            ["Professional", "Formal", "Friendly", "Persuasive"]
        )
    
    prompt = st.text_area("Describe your email requirement", height=150)
    
    if st.button("🚀 Generate Email"):
        if prompt.strip():
            with st.spinner("Generating..."):
                result = generate_email(prompt, tone, email_type)
                st.markdown("### Generated Email")
                st.markdown(f'<div class="generated-box">{result}</div>', unsafe_allow_html=True)
                
                if PDF_AVAILABLE:
                    pdf_bytes = generate_pdf(result)
                    st.download_button(
                        label="📥 Download as PDF",
                        data=pdf_bytes,
                        file_name="email.pdf",
                        mime="application/pdf"
                    )
        else:
            st.warning("Please enter email details")

# Feature 2: Smart Reply Generator
elif feature == "💬 Smart Reply":
    st.markdown("### AI Smart Reply Generator")
    st.info("Paste a received email and get AI-generated reply options")
    
    received_email = st.text_area("Paste received email", height=200)
    
    if st.button("💭 Generate Replies"):
        if received_email.strip():
            with st.spinner("Analyzing and generating replies..."):
                result = generate_reply(received_email)
                st.markdown("### Reply Options")
                st.markdown(f'<div class="generated-box">{result}</div>', unsafe_allow_html=True)
        else:
            st.warning("Please paste an email to reply to")

# Feature 3: Tone Analyzer
elif feature == "🎨 Tone Analyzer":
    st.markdown("### AI Tone Analyzer")
    st.info("Analyze email tone and get improvement suggestions")
    
    email_text = st.text_area("Paste your email", height=200)
    
    if st.button("📊 Analyze Tone"):
        if email_text.strip():
            with st.spinner("Analyzing..."):
                result = analyze_tone(email_text)
                st.markdown("### Analysis")
                st.markdown(f'<div class="generated-box">{result}</div>', unsafe_allow_html=True)
        else:
            st.warning("Please paste an email to analyze")

# Feature 4: Subject Line Suggestions
elif feature == "📌 Subject Lines":
    st.markdown("### AI Subject Line Generator")
    st.info("Generate multiple professional subject line options")
    
    topic = st.text_input("What is your email about?", placeholder="e.g., AI Internship Application")
    
    if st.button("💡 Generate Subjects"):
        if topic.strip():
            with st.spinner("Generating..."):
                result = generate_subject_lines(topic)
                st.markdown("### Subject Line Suggestions")
                st.markdown(f'<div class="generated-box">{result}</div>', unsafe_allow_html=True)
        else:
            st.warning("Please enter a topic")

# Feature 5: Real-Time Suggestions
elif feature == "⚡ Real-Time Suggestions":
    st.markdown("### Real-Time Email Suggestions")
    st.info("Get live suggestions as you type (like Grammarly)")
    
    email_draft = st.text_area("Start typing your email...", height=200)
    
    if email_draft.strip() and len(email_draft) > 20:
        with st.spinner("Getting suggestions..."):
            result = get_realtime_suggestions(email_draft)
            st.markdown("### Live Suggestions")
            st.markdown(f'<div class="generated-box">{result}</div>', unsafe_allow_html=True)
    elif email_draft:
        st.info("Type at least 20 characters for suggestions")

# Feature 6: Templates Gallery
elif feature == "🎭 Templates Gallery":
    st.markdown("### Email Templates Gallery")
    
    templates = {
        "Internship Request": "I am writing to express my interest in the Internship position...",
        "Leave Application": "I am writing to formally request leave from...",
        "Job Application": "I am excited to apply for the position of...",
        "Business Proposal": "I would like to propose a business collaboration...",
        "Complaint Email": "I am writing to bring to your attention...",
        "Thank You Email": "I wanted to express my gratitude for...",
        "Meeting Request": "I would like to schedule a meeting to discuss...",
        "Resignation Letter": "I am writing to formally notify my resignation..."
    }
    
    col_size = 3
    cols = st.columns(col_size)
    
    for idx, (template_name, template_desc) in enumerate(templates.items()):
        with cols[idx % col_size]:
            if st.button(f"📋 {template_name}", use_container_width=True):
                st.session_state.selected_template = template_desc
    
    if "selected_template" in st.session_state:
        st.markdown("### Template Preview")
        st.markdown(f'<div class="generated-box">{st.session_state.selected_template}</div>', unsafe_allow_html=True)

# Feature 7: Signature Generator
elif feature == "✍️ Signature Generator":
    st.markdown("### Professional Signature Generator")
    
    col1, col2 = st.columns(2)
    with col1:
        name = st.text_input("Full Name")
        designation = st.text_input("Designation")
        company = st.text_input("Company")
    with col2:
        email = st.text_input("Email")
        linkedin = st.text_input("LinkedIn URL (Optional)")
        phone = st.text_input("Phone (Optional)")
    
    if st.button("✨ Generate Signature"):
        if name and designation and email:
            with st.spinner("Creating signature..."):
                result = generate_signature(name, designation, email, company, linkedin, phone)
                st.markdown("### Your Signature")
                st.markdown(f'<div class="generated-box"><pre>{result}</pre></div>', unsafe_allow_html=True)
        else:
            st.warning("Please fill in Name, Designation, and Email")

# Feature 8: Formality Slider
elif feature == "🎚️ Formality Slider":
    st.markdown("### Formality Level Adjuster")
    
    email_text = st.text_area("Paste your email", height=150)
    formality = st.slider("Adjust Formality Level", min_value=1, max_value=10, value=5)
    
    formality_labels = {
        1: "Very Casual",
        3: "Casual",
        5: "Neutral",
        7: "Formal",
        10: "Very Corporate"
    }
    
    st.markdown(f"**Current Level:** {formality_labels.get(formality, formality_labels[5])}")
    
    if st.button("🔄 Rewrite with This Formality"):
        if email_text.strip():
            formality_map = {
                1: "very casual and friendly",
                3: "casual and friendly",
                5: "neutral and professional",
                7: "formal and professional",
                10: "very corporate and formal"
            }
            with st.spinner("Adjusting formality..."):
                result = rewrite_email(email_text, formality_map[formality])
                st.markdown("### Adjusted Email")
                st.markdown(f'<div class="generated-box">{result}</div>', unsafe_allow_html=True)
        else:
            st.warning("Please paste an email")

# Feature 9: Rewrite Tools
elif feature == "✏️ Rewrite Tools":
    st.markdown("### Email Rewrite Tools")
    
    email_text = st.text_area("Paste your email", height=150)
    
    col1, col2 = st.columns(2)
    with col1:
        if st.button("📌 Make Professional"):
            if email_text.strip():
                with st.spinner("Rewriting..."):
                    result = rewrite_email(email_text, "more professional and formal")
                    st.markdown(f'<div class="generated-box">{result}</div>', unsafe_allow_html=True)
        
        if st.button("👥 Make Friendly"):
            if email_text.strip():
                with st.spinner("Rewriting..."):
                    result = rewrite_email(email_text, "more friendly and approachable")
                    st.markdown(f'<div class="generated-box">{result}</div>', unsafe_allow_html=True)
    
    with col2:
        if st.button("✂️ Make Short"):
            if email_text.strip():
                with st.spinner("Rewriting..."):
                    result = rewrite_email(email_text, "concise and brief")
                    st.markdown(f'<div class="generated-box">{result}</div>', unsafe_allow_html=True)
        
        if st.button("💪 Make Persuasive"):
            if email_text.strip():
                with st.spinner("Rewriting..."):
                    result = rewrite_email(email_text, "more persuasive and compelling")
                    st.markdown(f'<div class="generated-box">{result}</div>', unsafe_allow_html=True)

# Feature 10: Multiple Output Variants
elif feature == "📄 Multiple Variants":
    st.markdown("### Generate Multiple Email Variants")
    st.info("Get 3 different versions of your email")
    
    email_base = st.text_area("Enter your email or requirements", height=150)
    variant_count = st.slider("Number of variants", min_value=2, max_value=5, value=3)
    
    if st.button("🎯 Generate Variants"):
        if email_base.strip():
            with st.spinner(f"Generating {variant_count} variants..."):
                result = generate_variants(email_base, variant_count)
                st.markdown("### Generated Variants")
                st.markdown(f'<div class="generated-box">{result}</div>', unsafe_allow_html=True)
                
                if PDF_AVAILABLE:
                    pdf_bytes = generate_pdf(result)
                    st.download_button(
                        label="📥 Download All Variants as PDF",
                        data=pdf_bytes,
                        file_name="email_variants.pdf",
                        mime="application/pdf"
                    )
        else:
            st.warning("Please enter email content")

# Footer
st.markdown("---")
st.markdown("🚀 **AI Email Generator Pro** | Powered by Google Gemini AI")
