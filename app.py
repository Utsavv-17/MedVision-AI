import streamlit as st
import os
from PIL import Image
import io
import google.generativeai as genai
import json
import re
from typing import Dict, Any, List

# Configure page
st.set_page_config(
    page_title="MedReport AI - Medical Image Analysis",
    page_icon="🏥",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better styling
st.markdown("""
<style>
    .main-header {
        text-align: center;
        padding: 2rem 0;
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        border-radius: 10px;
        margin-bottom: 2rem;
    }
    .report-section {
        background: #f8f9fa;
        padding: 1.5rem;
        border-radius: 10px;
        margin: 1rem 0;
        border-left: 4px solid #667eea;
    }
    .severity-critical {
        border-left-color: #dc3545;
        background: #f8d7da;
    }
    .severity-moderate {
        border-left-color: #fd7e14;
        background: #fff3cd;
    }
    .severity-mild {
        border-left-color: #ffc107;
        background: #fff3cd;
    }
    .severity-normal {
        border-left-color: #28a745;
        background: #d4edda;
    }
    .severity-badge {
        display: inline-block;
        padding: 0.5rem 1rem;
        border-radius: 20px;
        font-weight: bold;
        color: white;
        text-align: center;
        margin: 0.5rem 0;
    }
    .severity-critical-badge {
        background: #dc3545;
    }
    .severity-moderate-badge {
        background: #fd7e14;
    }
    .severity-mild-badge {
        background: #ffc107;
        color: #212529;
    }
    .severity-normal-badge {
        background: #28a745;
    }
    .finding-card {
        background: white;
        border: 1px solid #dee2e6;
        border-radius: 8px;
        padding: 1rem;
        margin: 0.75rem 0;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
    }
    .finding-high {
        border-left: 4px solid #dc3545;
    }
    .finding-medium {
        border-left: 4px solid #fd7e14;
    }
    .finding-low {
        border-left: 4px solid #ffc107;
    }
    .finding-normal {
        border-left: 4px solid #28a745;
    }
    .key-takeaway-item {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        padding: 1rem;
        margin: 0.5rem 0;
        border-radius: 8px;
        font-weight: 500;
    }
    .anatomical-list {
        background: white;
        border: 1px solid #dee2e6;
        border-radius: 8px;
        padding: 1rem;
        margin: 0.5rem 0;
    }
    .section-icon {
        font-size: 1.2rem;
        margin-right: 0.5rem;
    }
    .disclaimer {
        background: #fff3cd;
        border: 1px solid #ffeaa7;
        padding: 1rem;
        border-radius: 5px;
        margin: 1rem 0;
    }
    .upload-area {
        border: 2px dashed #667eea;
        border-radius: 10px;
        padding: 2rem;
        text-align: center;
        background: #f8f9ff;
    }
</style>
""", unsafe_allow_html=True)

def configure_gemini():
    """Configure Gemini AI with API key"""
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        st.error("⚠️ Please set GEMINI_API_KEY environment variable")
        st.info("You can get your API key from: https://makersuite.google.com/app/apikey")
        return None
    
    genai.configure(api_key=api_key)
    return genai.GenerativeModel('gemini-1.5-flash')

def analyze_medical_image(image: Image.Image, model) -> Dict[str, str]:
    """Analyze medical image using Gemini Vision API"""
    
    # Convert PIL Image to bytes
    img_byte_arr = io.BytesIO()
    image.save(img_byte_arr, format='PNG')
    img_byte_arr = img_byte_arr.getvalue()
    
    # Comprehensive prompt for medical image analysis
    prompt = """
You are MedVision AI, an expert radiologist and medical imaging specialist AI assistant.

Analyze the uploaded medical image (X-ray, CT scan, MRI, or ultrasound) and generate a structured AI educational report.

Generate a comprehensive structured AI educational medical report. Respond ONLY with valid JSON.

{
  "title": "AI Imaging Report",
  "severity": "Critical | Moderate | Mild | Normal",
  "image_description": "3-4 sentences describing modality, view, image quality, and overall appearance.",
  "anatomical_structures": ["Structure 1", "Structure 2", "Structure 3"],
  "findings": [
    { "level": "high | medium | low | normal", "title": "Finding name", "detail": "Clinical description with location and characteristics." }
  ],
  "ai_interpretation": "3-4 sentences describing what the findings suggest using clinical language.",
  "educational_explanation": "Explain the observations in simple language for non-medical users.",
  "key_takeaways": ["Takeaway 1", "Takeaway 2", "Takeaway 3", "Takeaway 4"],
  "safety_disclaimer": "This report is AI-generated educational content only and does NOT constitute a medical diagnosis."
}

Rules:
- Include 3–6 findings
- Include exactly 4 key takeaways
- Mention anatomical structures when visible
- Be educational, not diagnostic
- If uncertain, say so clearly
- Ensure all JSON fields are populated
- Return ONLY the JSON object, no additional text
"""
    
    try:
        response = model.generate_content([prompt, img_byte_arr])
        return parse_gemini_response(response.text)
    except Exception as e:
        st.error(f"Error analyzing image: {str(e)}")
        return None

def clean_json_response(response_text: str) -> str:
    """Clean and extract JSON from AI response"""
    # Remove markdown code blocks
    response_text = re.sub(r'```json\s*', '', response_text)
    response_text = re.sub(r'```\s*', '', response_text)
    
    # Remove any text before the first { and after the last }
    start_idx = response_text.find('{')
    end_idx = response_text.rfind('}')
    
    if start_idx != -1 and end_idx != -1 and end_idx > start_idx:
        response_text = response_text[start_idx:end_idx + 1]
    
    # Fix common JSON issues
    response_text = response_text.replace('\n', ' ')
    response_text = re.sub(r'\s+', ' ', response_text)
    response_text = response_text.strip()
    
    return response_text

def parse_gemini_response(response_text: str) -> Dict[str, str]:
    """Parse Gemini JSON response into structured sections"""
    
    try:
        # Clean the response
        cleaned_response = clean_json_response(response_text)
        
        # Parse JSON
        data = json.loads(cleaned_response)
        
        # Ensure all required fields exist with defaults
        sections = {
            "Title": data.get("title", "AI Imaging Report"),
            "Severity": data.get("severity", "Normal"),
            "Image Description": data.get("image_description", "No description available"),
            "Anatomical Structures": format_anatomical_structures(data.get("anatomical_structures", [])),
            "Findings": format_findings(data.get("findings", [])),
            "AI Interpretation": data.get("ai_interpretation", "No interpretation available"),
            "Educational Explanation": data.get("educational_explanation", "No educational explanation available"),
            "Key Takeaways": format_key_takeaways(data.get("key_takeaways", [])),
            "Safety Disclaimer": data.get("safety_disclaimer", "This report is AI-generated educational content only and does NOT constitute a medical diagnosis.")
        }
        
        return sections
        
    except json.JSONDecodeError as e:
        st.error(f"JSON parsing error: {str(e)}")
        return {
            "Title": "Parsing Error",
            "Image Description": f"Unable to parse AI response. Raw response: {response_text[:500]}...",
            "Safety Disclaimer": "This report could not be properly parsed. Please try again."
        }
    except Exception as e:
        st.error(f"Error processing response: {str(e)}")
        return {
            "Title": "Processing Error", 
            "Image Description": f"Error processing AI response: {str(e)}",
            "Safety Disclaimer": "This report encountered an error during processing. Please try again."
        }

def format_anatomical_structures(structures: List[str]) -> str:
    """Format anatomical structures as styled bullet list"""
    if not structures:
        return '<div class="anatomical-list">🏥 No specific anatomical structures identified</div>'
    
    formatted_items = []
    for structure in structures:
        formatted_items.append(f'🏥 {structure}')
    
    return f'''
    <div class="anatomical-list">
        <strong>📍 Identified Structures:</strong><br>
        {"<br>".join(formatted_items)}
    </div>
    '''

def format_findings(findings: List[Dict[str, str]]) -> str:
    """Format findings as styled cards with severity indicators"""
    if not findings:
        return '<div class="finding-card finding-normal">🔍 No specific findings identified</div>'
    
    formatted = []
    for i, finding in enumerate(findings, 1):
        level = finding.get('level', 'normal').lower()
        title = finding.get('title', f'Finding {i}')
        detail = finding.get('detail', 'No details available')
        
        level_emoji = {
            'high': '🔴',
            'medium': '🟡', 
            'low': '🟢',
            'normal': '🔵'
        }.get(level, '⚪')
        
        level_class = f'finding-{level}'
        level_label = level.title()
        
        formatted.append(f'''
        <div class="finding-card {level_class}">
            <div style="display: flex; align-items: center; margin-bottom: 0.5rem;">
                <span style="font-size: 1.2rem; margin-right: 0.5rem;">{level_emoji}</span>
                <strong>{title}</strong>
                <span style="margin-left: auto; background: #6c757d; color: white; padding: 0.25rem 0.5rem; border-radius: 12px; font-size: 0.8rem;">{level_label}</span>
            </div>
            <div style="color: #6c757d; font-size: 0.9rem;">
                {detail}
            </div>
        </div>
        ''')
    
    return "\n".join(formatted)

def format_key_takeaways(takeaways: List[str]) -> str:
    """Format key takeaways as highlighted cards"""
    if not takeaways:
        return '<div class="key-takeaway-item">📝 No key takeaways available</div>'
    
    # Ensure we have exactly 4 takeaways
    while len(takeaways) < 4:
        takeaways.append("Additional analysis may provide more insights.")
    
    formatted = []
    for i, takeaway in enumerate(takeaways[:4], 1):
        formatted.append(f'''
        <div class="key-takeaway-item">
            <div style="display: flex; align-items: center;">
                <span style="font-size: 1.5rem; margin-right: 0.75rem;">🎯</span>
                <div>
                    <strong>Key Point {i}:</strong><br>
                    {takeaway}
                </div>
            </div>
        </div>
        ''')
    
    return "\n".join(formatted)
def display_report(report_data: Dict[str, str]):
    """Display the structured medical report with enhanced formatting"""
    st.markdown('<div class="main-header"><h1>📋 AI Medical Image Report</h1></div>', unsafe_allow_html=True)
    
    # Display Title and Severity prominently
    if "Title" in report_data and report_data["Title"].strip():
        st.markdown(f"# {report_data['Title']}")
    
    if "Severity" in report_data and report_data["Severity"].strip():
        severity = report_data["Severity"].lower()
        severity_class = f"severity-{severity}-badge"
        
        st.markdown(f'''
        <div style="text-align: center; margin: 1rem 0;">
            <span class="severity-badge {severity_class}">
                🚨 {report_data["Severity"].upper()} SEVERITY
            </span>
        </div>
        ''', unsafe_allow_html=True)
    
    # Display other sections with icons
    section_config = {
        "Image Description": {"icon": "🖼️", "html": False},
        "Anatomical Structures": {"icon": "🏥", "html": True}, 
        "Findings": {"icon": "🔍", "html": True},
        "AI Interpretation": {"icon": "🤖", "html": False},
        "Educational Explanation": {"icon": "📚", "html": False},
        "Key Takeaways": {"icon": "🎯", "html": True},
        "Safety Disclaimer": {"icon": "⚠️", "html": True}
    }
    
    for section_name, config in section_config.items():
        if section_name in report_data and report_data[section_name].strip():
            content = report_data[section_name]
            
            st.markdown(f'<div class="report-section">', unsafe_allow_html=True)
            st.markdown(f"### <span class='section-icon'>{config['icon']}</span>{section_name}", unsafe_allow_html=True)
            
            if config["html"]:
                st.markdown(content, unsafe_allow_html=True)
            else:
                st.markdown(content)
            
            st.markdown('</div>', unsafe_allow_html=True)
    
    # Additional disclaimer
    st.markdown("""
    <div class="disclaimer">
        <strong>⚠️ IMPORTANT MEDICAL DISCLAIMER:</strong><br>
        This AI-generated report is for educational and informational purposes only and does not constitute 
        medical advice, diagnosis, or treatment. Always consult qualified healthcare professionals for 
        medical concerns and decisions. This tool should not be used as a substitute for professional medical judgment.
    </div>
    """, unsafe_allow_html=True)

def main():
    """Main application function"""
    
    # Header
    st.markdown("""
    <div class="main-header">
        <h1>🏥 MedReport AI</h1>
        <p>AI-Powered Medical Image Analysis & Reporting</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Sidebar for API key configuration
    with st.sidebar:
        st.header("⚙️ Configuration")
        st.info("Make sure to set your GEMINI_API_KEY environment variable")
        
        st.markdown("""
        **How to get API key:**
        1. Visit [Google AI Studio](https://makersuite.google.com/app/apikey)
        2. Create a new API key
        3. Set environment variable: `GEMINI_API_KEY=your_key_here`
        """)
        
        st.markdown("---")
        st.markdown("**Supported Formats:**")
        st.markdown("• PNG, JPG, JPEG")
        st.markdown("• X-ray, MRI, CT, Ultrasound")
    
    # Main content area
    col1, col2 = st.columns([1, 1])
    
    with col1:
        st.header("📤 Upload Medical Image")
        
        # File uploader
        uploaded_file = st.file_uploader(
            "Choose a medical image...",
            type=['png', 'jpg', 'jpeg'],
            help="Upload X-ray, MRI, CT scan, or ultrasound images"
        )
        
        if uploaded_file is not None:
            # Display uploaded image
            image = Image.open(uploaded_file)
            st.image(image, caption="Uploaded Medical Image", use_column_width=True)
            
            # Image info
            st.info(f"Image Details: {image.size[0]}x{image.size[1]} pixels")
            
            # Analyze button
            if st.button("🔍 Generate AI Report", type="primary", use_container_width=True):
                with st.spinner("🤖 AI is analyzing the image..."):
                    # Configure Gemini
                    model = configure_gemini()
                    if model:
                        # Analyze the image
                        report_data = analyze_medical_image(image, model)
                        
                        if report_data:
                            # Store report in session state
                            st.session_state.report_data = report_data
                            st.success("✅ Analysis complete!")
    
    with col2:
        st.header("📊 AI Analysis Report")
        
        # Display report if available
        if 'report_data' in st.session_state and st.session_state.report_data:
            display_report(st.session_state.report_data)
        else:
            st.info("👈 Upload an image and click 'Generate AI Report' to see the analysis here")
    
    # Footer
    st.markdown("---")
    st.markdown("""
    <div style='text-align: center; color: #666;'>
        <p>MedReport AI - Educational Medical Image Analysis Tool</p>
        <p>Built with Streamlit & Google Gemini Vision API</p>
    </div>
    """, unsafe_allow_html=True)

if __name__ == "__main__":
    main()
