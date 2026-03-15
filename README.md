# MedReport AI - Medical Image Analysis Tool

🏥 An AI-powered web application for analyzing medical images and generating structured reports using Google's Gemini Vision API.

## 🚀 Features

- **Image Upload Interface**: Easy-to-use interface for uploading medical images (X-ray, MRI, CT scans, ultrasound)
- **AI-Powered Analysis**: Uses Google Gemini Vision API for intelligent image analysis
- **Structured Reports**: Generates comprehensive reports with multiple sections
- **Educational Focus**: Provides educational explanations rather than medical diagnoses
- **Responsive Design**: Modern, user-friendly interface built with Streamlit

## 📋 Report Sections

The AI generates reports with the following sections:
- **Image Description**: Type of medical image and anatomical region
- **Detected Structures**: Key anatomical structures visible
- **Observed Patterns**: Patterns, densities, or abnormalities
- **AI Interpretation**: AI's interpretation of findings
- **Educational Explanation**: Medical significance of observations
- **Key Takeaways**: Summary of important points

## ⚠️ Important Disclaimer

*This AI-generated report is for educational and informational purposes only and does not constitute medical advice, diagnosis, or treatment. Always consult qualified healthcare professionals for medical concerns and decisions.*

## 🛠️ Technology Stack

- **Frontend**: Streamlit
- **Backend**: Python
- **AI Model**: Google Gemini Vision API
- **Image Processing**: Pillow (PIL)

## 📦 Installation

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd medreport-ai
   ```

2. **Create virtual environment** (recommended)
   ```bash
   python -m venv venv
   # On Windows
   venv\Scripts\activate
   # On macOS/Linux
   source venv/bin/activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up API key**
   - Get your Gemini API key from [Google AI Studio](https://makersuite.google.com/app/apikey)
   - Set environment variable:
     ```bash
     # On Windows
     set GEMINI_API_KEY=your_api_key_here
     
     # On macOS/Linux
     export GEMINI_API_KEY=your_api_key_here
     ```
   - Or create a `.env` file:
     ```
     GEMINI_API_KEY=your_api_key_here
     ```

## 🚀 Running the Application

```bash
streamlit run app.py
```

The application will open in your web browser at `http://localhost:8501`

## 📁 Project Structure

```
medreport-ai/
├── app.py                 # Main Streamlit application
├── requirements.txt       # Python dependencies
├── README.md             # Project documentation
├── .env                  # Environment variables (create this)
└── .gitignore           # Git ignore file (create this)
```

## 🔧 Configuration

### Environment Variables

Create a `.env` file in the project root:

```env
GEMINI_API_KEY=your_gemini_api_key_here
```

### Supported Image Formats

- PNG
- JPG/JPEG

### Supported Medical Image Types

- X-ray images
- MRI scans
- CT scans
- Ultrasound images

## 🎯 Usage Instructions

1. **Upload Image**: Use the file uploader to select a medical image
2. **Preview**: The uploaded image will be displayed for verification
3. **Generate Report**: Click "Generate AI Report" to analyze the image
4. **View Results**: Review the structured AI-generated report
5. **Disclaimer**: Always read the disclaimer and consult healthcare professionals

## 🐛 Troubleshooting

### Common Issues

1. **API Key Error**
   - Ensure your GEMINI_API_KEY is set correctly
   - Check that the API key is valid and active

2. **Image Upload Issues**
   - Ensure image format is supported (PNG, JPG, JPEG)
   - Check file size (should be reasonable for web upload)

3. **Analysis Errors**
   - Verify internet connection for API calls
   - Check if the image is clear and medically relevant

### Getting Help

- Check the [Streamlit documentation](https://docs.streamlit.io/)
- Review [Google Generative AI documentation](https://ai.google.dev/docs)
- Create an issue for bugs or feature requests

## 🔒 Privacy & Security

- Images are processed through Google's Gemini API
- No images are stored permanently on the server
- API keys should be kept secure and not shared
- Consider privacy implications when using patient data

## 📄 License

This project is for educational purposes. Please ensure compliance with medical data regulations (HIPAA, GDPR, etc.) if using with real patient data.

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## 📞 Support

For questions or support:
- Create an issue in the repository
- Check the troubleshooting section
- Review the documentation

---

**Built with ❤️ using Streamlit and Google Gemini Vision API**
