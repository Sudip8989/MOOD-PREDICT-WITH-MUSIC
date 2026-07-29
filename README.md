🎵 Mood-Based Indian Music Recommender

A Streamlit-based AI application that detects a user's facial emotion using DeepFace and recommends an appropriate Indian music playlist. The application supports multiple image input methods and uses a robust multi-backend face detection system for improved accuracy.

✨ Features
😊 Detects 7 facial emotions:
Happy
Sad
Angry
Neutral
Fear
Surprise
Disgust
📷 Multiple input methods
Native System Webcam (OpenCV)
Browser Camera (Streamlit)
Image Upload (JPG/PNG)
🤖 Robust AI emotion detection
SSD
OpenCV
MTCNN
RetinaFace (Fallback)
🎯 Multi-frame emotion stabilization for improved accuracy
🎵 Automatically recommends mood-based Indian music playlists
🌐 Opens matching YouTube playlist with a single click
🎨 Modern premium Streamlit interface
🛠️ Technologies Used
Python 3.x
Streamlit
DeepFace
OpenCV
NumPy
Pillow
TensorFlow / Keras (used internally by DeepFace)
2. Create a Virtual Environment
Windows
python -m venv venv

venv\Scripts\activate
macOS / Linux
python3 -m venv venv

source venv/bin/activate
3. Install Dependencies
pip install -r requirements.txt
4. Run the Application
streamlit run app.py

Or simply use the provided launcher scripts:

Windows
run_windows.bat

📷 Supported Input Modes
✅ System Camera
OpenCV native webcam
Live preview
Multi-frame stabilization
✅ Browser Camera
Uses Streamlit's camera input
No software installation required
✅ Upload Image
JPG
JPEG
PNG
