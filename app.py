import sys
import time
import os

# 1. IMMEDIATE BOOTSTRAP CHECK
# We ensure dependencies exist BEFORE attempting to import them fully.
dependencies_installed = True
missing_dep = ""
try:
    import streamlit as st
    import cv2
    import numpy as np
    from PIL import Image
    # DeepFace is required now during capture for real-time averaging
    from deepface import DeepFace
except ModuleNotFoundError as e:
    dependencies_installed = False
    missing_dep = e.name

if not dependencies_installed:
    # Print helpful error to console
    print("\n" + "="*80)
    print(f" [ERROR] Missing dependency: '{missing_dep}'")
    print("="*80)
    print(" It looks like you ran 'app.py' directly using your global Python environment.")
    print(" This project is designed to run in a dedicated virtual environment with")
    print(" automatic package setup.")
    print("\n Please close this and run the appropriate launcher script for your OS:")
    print("    👉 On Windows: Double-click 'run_windows.bat'")
    print("    👉 On macOS/Linux: Run './run_mac_linux.sh' in your terminal")
    print("="*80 + "\n")
    
    # If Streamlit is partially loaded, show error in browser too
    if 'st' in globals():
        st.error(f"Missing dependency: **{missing_dep}**. Please run the project using the included launcher script (`run_windows.bat` or `run_mac_linux.sh`) instead of running `app.py` directly.")
        st.stop()
    sys.exit(1)


# Page Configuration
st.set_page_config(
    page_title="Mood-Based Indian Music Recommender",
    page_icon="🎵",
    layout="centered",
    initial_sidebar_state="collapsed",
)

# Custom Premium Styling
st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;500;600;700;800&family=Inter:wght@300;400;500;600;700&display=swap');

    /* Global styles */
    .stApp {
        background: radial-gradient(circle at 10% 20%, rgba(15, 12, 30, 1) 0%, rgba(20, 15, 45, 1) 40%, rgba(8, 5, 20, 1) 90%);
        font-family: 'Inter', sans-serif;
        color: #e2e8f0;
    }

    /* Main container card */
    .main-card {
        background: rgba(255, 255, 255, 0.03);
        border: 1px solid rgba(255, 255, 255, 0.08);
        border-radius: 24px;
        padding: 3rem 2.5rem;
        backdrop-filter: blur(20px);
        -webkit-backdrop-filter: blur(20px);
        box-shadow: 0 20px 50px rgba(0, 0, 0, 0.5);
        margin-top: 1.5rem;
        margin-bottom: 2rem;
    }

    /* Custom Header text */
    h1, h2, h3, h4 {
        font-family: 'Outfit', sans-serif !important;
        font-weight: 700;
        letter-spacing: -0.5px;
    }

    .title-gradient {
        font-size: 2.8rem;
        background: linear-gradient(135deg, #FF9933 0%, #FFFFFF 50%, #128807 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        text-align: center;
        margin-bottom: 0.25rem;
        font-weight: 800;
        filter: drop-shadow(0px 2px 10px rgba(255, 255, 255, 0.15));
    }

    .subtitle {
        font-size: 1.15rem;
        color: #94a3b8;
        text-align: center;
        margin-bottom: 2.5rem;
        font-weight: 300;
        letter-spacing: 0.5px;
    }

    /* Result styling */
    .result-section {
        border-radius: 18px;
        padding: 2.5rem;
        margin-top: 2rem;
        text-align: center;
        border: 1px solid rgba(255, 255, 255, 0.12);
        background: rgba(255, 255, 255, 0.02);
        animation: slideUp 0.6s cubic-bezier(0.16, 1, 0.3, 1);
        box-shadow: 0 10px 30px rgba(0, 0, 0, 0.25);
    }

    @keyframes slideUp {
        from {
            opacity: 0;
            transform: translateY(20px);
        }
        to {
            opacity: 1;
            transform: translateY(0);
        }
    }

    .emotion-display {
        font-size: 4rem;
        margin-bottom: 0.5rem;
        animation: pulse 2s infinite ease-in-out;
    }

    @keyframes pulse {
        0%, 100% { transform: scale(1); }
        50% { transform: scale(1.08); }
    }

    .detected-mood {
        font-size: 1.8rem;
        font-weight: 700;
        margin-bottom: 1rem;
        text-transform: capitalize;
    }

    .playlist-desc {
        color: #cbd5e1;
        font-size: 1.1rem;
        margin-bottom: 2rem;
        max-width: 480px;
        margin-left: auto;
        margin-right: auto;
        line-height: 1.5;
    }

    /* Recommendation Button */
    .music-btn {
        display: inline-flex;
        align-items: center;
        justify-content: center;
        padding: 1rem 2.5rem;
        font-size: 1.25rem;
        font-weight: 700;
        color: #ffffff !important;
        text-decoration: none !important;
        border-radius: 50px;
        transition: all 0.3s cubic-bezier(0.25, 0.8, 0.25, 1);
        box-shadow: 0 10px 25px rgba(0, 0, 0, 0.3);
        border: 1px solid rgba(255, 255, 255, 0.2);
    }

    .music-btn:hover {
        transform: translateY(-3px) scale(1.03);
        box-shadow: 0 15px 30px rgba(255, 255, 255, 0.15);
        filter: brightness(1.15);
    }

    .music-btn:active {
        transform: translateY(1px);
    }

    /* Hide standard Streamlit elements */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    header {visibility: hidden;}
    
    /* Styled capture button */
    .stButton > button {
        background: linear-gradient(135deg, #4f46e5 0%, #7c3aed 100%) !important;
        border: none !important;
        color: white !important;
        padding: 0.8rem 2rem !important;
        font-size: 1.1rem !important;
        font-weight: 600 !important;
        border-radius: 50px !important;
        transition: all 0.25s ease !important;
        width: 100% !important;
        box-shadow: 0 8px 20px rgba(99, 102, 241, 0.3) !important;
    }

    .stButton > button:hover {
        transform: translateY(-2px);
        box-shadow: 0 12px 24px rgba(124, 58, 237, 0.4) !important;
        background: linear-gradient(135deg, #4338ca 0%, #6d28d9 100%) !important;
    }

    .stButton > button:active {
        transform: translateY(1px);
    }

    /* Tabs styling */
    .stTabs [data-baseweb="tab-list"] {
        gap: 8px;
        background-color: rgba(255, 255, 255, 0.02);
        padding: 6px;
        border-radius: 12px;
        border: 1px solid rgba(255, 255, 255, 0.05);
    }

    .stTabs [data-baseweb="tab"] {
        height: 40px;
        white-space: pre-wrap;
        border-radius: 8px;
        background-color: transparent;
        border: none;
        color: #94a3b8;
        font-weight: 500;
        transition: all 0.2s ease;
    }

    .stTabs [aria-selected="true"] {
        background-color: rgba(255, 255, 255, 0.08) !important;
        color: #ffffff !important;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# Playlist/Mood Configurations
MOOD_MAPPINGS = {
    "happy": {
        "emoji": "😊",
        "playlist_name": "Upbeat Bollywood / Bhangra Dance Hits",
        "search_query": "upbeat bollywood bhangra dance hits",
        "bg_gradient": "linear-gradient(135deg, #f59e0b 0%, #d97706 100%)",
        "description": "You're radiating happiness! Let's amplify that positive energy with high-octane Bollywood beats and Bhangra rhythms.",
    },
    "sad": {
        "emoji": "😢",
        "playlist_name": "Soulful Ghazals / Melancholy Arijit Singh Tracks",
        "search_query": "soulful ghazals melancholy arijit singh tracks",
        "bg_gradient": "linear-gradient(135deg, #2563eb 0%, #1d4ed8 100%)",
        "description": "Feeling low? That's completely human. Take comfort in the beautiful, soulful ghazals and emotional voice of Arijit Singh.",
    },
    "angry": {
        "emoji": "😠",
        "playlist_name": "Calming Indian Classical / Bansuri (Flute) Music",
        "search_query": "calming indian classical bansuri flute music",
        "bg_gradient": "linear-gradient(135deg, #dc2626 0%, #b91c1c 100%)",
        "description": "Feeling frustrated or angry? Unwind and let go. The serene, meditative vibrations of Bansuri (flute) and Indian Classical ragas will soothe you.",
    },
    "disgust": {
        "emoji": "🤢",
        "playlist_name": "Calming Indian Classical / Bansuri (Flute) Music",
        "search_query": "calming indian classical bansuri flute music",
        "bg_gradient": "linear-gradient(135deg, #10b981 0%, #047857 100%)",
        "description": "Cleanse your mind. Shift your focus and find peace with calming, meditative Indian instrumentals.",
    },
    "neutral": {
        "emoji": "😐",
        "playlist_name": "Indian Lo-Fi / Chill Indie Beats",
        "search_query": "indian lofi chill indie beats",
        "bg_gradient": "linear-gradient(135deg, #6b7280 0%, #4b5563 100%)",
        "description": "Perfect stability. Maintain your calm flow with soothing Indian Lo-Fi covers and relaxed independent music.",
    },
    "surprise": {
        "emoji": "😲",
        "playlist_name": "Soothing Sufi / Devotional Music",
        "search_query": "soothing sufi devotional music",
        "bg_gradient": "linear-gradient(135deg, #8b5cf6 0%, #6d28d9 100%)",
        "description": "What an unexpected moment! Elevate your state with beautiful, mystical Sufi compositions and calm spiritual music.",
    },
    "fear": {
        "emoji": "😨",
        "playlist_name": "Soothing Sufi / Devotional Music",
        "search_query": "soothing sufi devotional music",
        "bg_gradient": "linear-gradient(135deg, #374151 0%, #1f2937 100%)",
        "description": "Anxious or startled? Take a deep breath. Re-center yourself with reassuring, peaceful spiritual rhythms.",
    }
}


def get_youtube_url(query):
    # Formulates YouTube search url
    import urllib.parse
    escaped_query = urllib.parse.quote_plus(query)
    return f"https://www.youtube.com/results?search_query={escaped_query}"


# ==========================================
# ROBUST EMOTION DETECTION ENGINE
# ==========================================

def analyze_emotion_core(image_np, enforce_detection=True, fast_mode=False):
    """
    Core function to analyze a SINGLE image frame.
    1. Downscales high-resolution images to max 800px to optimize face detection speed.
    2. Runs either in 'fast_mode' (falls back sequentially) or 'consensus_mode' (runs SSD, OpenCV, MTCNN and averages).
    3. Mitigates 'neutral' over-prediction by preferring a strong active emotion within 25.0% of neutral.
    4. Falls back to RetinaFace only if all fast detectors fail.
    Returns: (emotion_probabilities, successful_backend) on success, or (None, error_message) on failure.
    """
    try:
        # Resize image if it's too large to improve performance (DeepFace resizes to 48x48 internally anyway)
        h, w = image_np.shape[:2]
        max_dim = 800
        if max(h, w) > max_dim:
            scale = max_dim / max(h, w)
            new_size = (int(w * scale), int(h * scale))
            image_np = cv2.resize(image_np, new_size, interpolation=cv2.INTER_AREA)
    except Exception:
        # Fail-safe: if image_np isn't a standard numpy array, proceed without resizing
        pass

    fast_backends = ['ssd', 'opencv', 'mtcnn']
    last_err = None
    
    if fast_mode:
        # Fast mode: run sequentially until first success
        for backend in fast_backends:
            try:
                analysis = DeepFace.analyze(
                    img_path=image_np,
                    actions=['emotion'],
                    enforce_detection=enforce_detection,
                    detector_backend=backend,
                    align=True,
                    silent=True
                )
                
                if isinstance(analysis, list):
                    result = analysis[0]
                else:
                    result = analysis
                    
                return result['emotion'], backend
            except Exception as e:
                last_err = str(e)
                continue
    else:
        # Consensus mode: run all fast detectors and average results
        results = {}
        for backend in fast_backends:
            try:
                analysis = DeepFace.analyze(
                    img_path=image_np,
                    actions=['emotion'],
                    enforce_detection=enforce_detection,
                    detector_backend=backend,
                    align=True,
                    silent=True
                )
                
                if isinstance(analysis, list):
                    result = analysis[0]
                else:
                    result = analysis
                    
                results[backend] = result['emotion']
            except Exception as e:
                last_err = str(e)
                continue
                
        if results:
            # Average probabilities
            avg_probs = {emotion: 0.0 for emotion in ['angry', 'disgust', 'fear', 'happy', 'sad', 'surprise', 'neutral']}
            for res in results.values():
                for emotion, score in res.items():
                    avg_probs[emotion] += score / len(results)
                    
            # Neutral mitigation: if neutral is dominant but an active emotion is within 25.0%, prefer active
            sorted_emotions = sorted(avg_probs.items(), key=lambda x: x[1], reverse=True)
            top_emotion, top_score = sorted_emotions[0]
            if top_emotion == 'neutral' and len(sorted_emotions) > 1:
                second_emotion, second_score = sorted_emotions[1]
                if (top_score - second_score) < 25.0:
                    avg_probs[top_emotion], avg_probs[second_emotion] = avg_probs[second_emotion], avg_probs[top_emotion]
                    
            backends_str = ", ".join(sorted(results.keys()))
            return avg_probs, backends_str

    # Ultimate fallback to RetinaFace (slow but extremely robust) if all fast detectors failed
    try:
        analysis = DeepFace.analyze(
            img_path=image_np,
            actions=['emotion'],
            enforce_detection=enforce_detection,
            detector_backend='retinaface',
            align=True,
            silent=True
        )
        
        if isinstance(analysis, list):
            result = analysis[0]
        else:
            result = analysis
            
        return result['emotion'], 'retinaface'
    except Exception as e:
        last_err = str(e)

    # Clean up error message for display
    clean_err = str(last_err).encode('ascii', 'ignore').decode('ascii')
    if "Face could not be detected" in clean_err:
        clean_err = (
            "No face detected in the image. Please make sure:\n"
            "1. Your face is fully visible and not blocked.\n"
            "2. There is adequate lighting on your face.\n"
            "3. You are looking directly at the camera."
        )
    return None, clean_err


def capture_opencv_frame_and_average():
    """
    Live Feed & Advanced Fleeting Expression Stabilization.
    1. Opens a native live camera window.
    2. Listens for the SPACE key to trigger capture.
    3. Quickly captures a sequence of 5 frames.
    4. Runs fast-mode sequential analysis on each frame.
    5. Averages the emotion probability vectors and mitigates neutral bias.
    """
    # Disable Windows MSMF Hardware Transformations to avoid hardware locks
    os.environ["OPENCV_VIDEOIO_MSMF_ENABLE_HW_TRANSFORMS"] = "0"
    
    # Open local default camera
    cap = cv2.VideoCapture(0, cv2.CAP_MSMF)

    if not cap.isOpened():
        return None, None, None, "Could not access your system's webcam."
    
    # Warm up camera hardware to adjust exposure
    time.sleep(1.5)
    
    final_averaged_emotion = None
    final_averaged_confidence = None
    snapshot_rgb = None
    window_name = "Mood-Based Indian Music Recommender - Press SPACE to Capture (ESC to Cancel)"
    
    # Start the live feed loop
    while True:
        ret, frame = cap.read()
        if not ret:
            # Try once more in case of transient error
            ret, frame = cap.read()
            if not ret:
                break
            
        # Flip the frame horizontally like a mirror
        live_feed_frame = cv2.flip(frame, 1)
        
        # Display the live feed in a native window
        cv2.imshow(window_name, live_feed_frame)
        
        # Force the window to the front
        try:
            cv2.setWindowProperty(window_name, cv2.WND_PROP_TOPMOST, 1)
        except Exception:
            pass 

        # Listen for key presses (checks every 1 millisecond)
        key = cv2.waitKey(1) & 0xFF
        
        # SPACEBAR pressed: Capture sequence and stabilize expression
        if key == 32:  
            print("\n[INFO] SPACE pressed. Stabilizing expression (capturing 5 frames)...")
            
            # Show visual processing feedback in the native window
            overlay = live_feed_frame.copy()
            cv2.putText(overlay, "Stabilizing Expression... Keep Posing!", (50, 50), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2, cv2.LINE_AA)
            cv2.imshow(window_name, overlay)
            cv2.waitKey(100) # Small pause for feedback
            
            captured_frame_list = []
            emotion_vectors = []
            snapshot_frame_list = []
            backends_used = set()
            
            # Capture sequence of 5 frames rapidly
            for _ in range(5):
                ret_stab, frame_stab = cap.read()
                if ret_stab:
                    current_process_rgb = cv2.cvtColor(cv2.flip(frame_stab, 1), cv2.COLOR_BGR2RGB)
                    captured_frame_list.append(current_process_rgb)
                    snapshot_frame_list.append(current_process_rgb)
            
            print("[INFO] Sequencing complete. Running emotion detection...")
            successful_analytic_counts = 0
            
            for frame_analytics in captured_frame_list:
                # Use fast_mode=True for sequence captures to maintain performance
                emotion_probs, backend_or_err = analyze_emotion_core(frame_analytics, enforce_detection=True, fast_mode=True)
                if emotion_probs is not None:
                    emotion_vectors.append(emotion_probs)
                    backends_used.add(backend_or_err)
                    successful_analytic_counts += 1
            
            # Aggregation logic
            if successful_analytic_counts > 0:
                total_probs = {emotion_key: 0.0 for emotion_key in MOOD_MAPPINGS.keys()}
                total_probs['disgust'] = 0.0

                # Sum all probability scores
                for vector in emotion_vectors:
                    for emotion_key, score in vector.items():
                        total_probs[emotion_key] += score
                
                # Compute averaged mood probabilities
                averaged_probs = {emotion_key: score / successful_analytic_counts for emotion_key, score in total_probs.items()}
                
                # Neutral mitigation for averaged sequence
                sorted_emotions = sorted(averaged_probs.items(), key=lambda x: x[1], reverse=True)
                top_emotion, top_score = sorted_emotions[0]
                if top_emotion == 'neutral' and len(sorted_emotions) > 1:
                    second_emotion, second_score = sorted_emotions[1]
                    if (top_score - second_score) < 25.0:
                        averaged_probs[top_emotion], averaged_probs[second_emotion] = averaged_probs[second_emotion], averaged_probs[top_emotion]

                final_averaged_emotion = max(averaged_probs, key=averaged_probs.get)
                final_averaged_confidence = averaged_probs[final_averaged_emotion]
                
                # Store successful detector backends in session state
                st.session_state['detected_backend'] = ", ".join(sorted(backends_used))
                
                # Snapshot: Select first frame from sequence
                snapshot_rgb = snapshot_frame_list[0]
                break
            else:
                cap.release()
                cv2.destroyAllWindows()
                return None, None, None, (
                    "Could not detect a face across the captured sequence.\n\n"
                    "Please ensure adequate lighting and look directly into the camera."
                )
                
        elif key == 27:  # ESC key
            break
            
    # Clean up and close the window
    cap.release()
    cv2.destroyAllWindows()
    
    if final_averaged_emotion is None:
        return None, None, None, "Capture cancelled by user."
        
    return snapshot_rgb, final_averaged_emotion, final_averaged_confidence, None


# ==========================================
# UI Layout Rendering
# ==========================================
st.markdown('<div class="main-card">', unsafe_allow_html=True)
st.markdown('<h1 class="title-gradient">Mood-Based Indian Music Recommender </h1>', unsafe_allow_html=True)
st.markdown('<div class="subtitle">Robust Indian Music Recommender with Multi-Backend Face Detection</div>', unsafe_allow_html=True)

# Introduction & Info Card
st.info(
    "💡 **Robust Face Detection:** This upgraded version uses a multi-backend detector fallback chain "
    "(`SSD` ➔ `OpenCV` ➔ `MTCNN` ➔ `RetinaFace`). If one detector fails due to lighting or angle, the next in the sequence automatically attempts to find your face, maximizing success. "
    "\n\n*Note: The System Camera utilizes multi-frame averaging to stabilize expression prediction by capturing 5 fast frames upon pressing SPACE.*"
)

# Tabs for inputs
tab1, tab2, tab3 = st.tabs([
    "📷 System Camera (Stabilized Live Feed)", 
    "🌐 Browser Camera (Streamlit)", 
    "📁 Upload Image (Fallback)"
])

captured_image = None
stabilized_emotion = None
stabilized_confidence = None
trigger_analysis = False

# TAB 1: Native OpenCV with Live Feed, Multi-Frame Sequence & SPACE Capture
with tab1:
    st.markdown("### Capture using Local System Webcam")
    st.write("Reads directly using OpenCV and advanced MSMF fixes. Highly accurate but requires desktop permissions.")
    
    if st.button("📸 Open Live Camera"):
        st.info("A new camera window will open! Position yourself directly in front of the lens.\n\n"
                "👉 Press **SPACEBAR** to capture a sequence of 5 frames and stabilize your expression, or **ESC** to cancel.")
        
        with st.spinner("Starting live camera feed..."):
            img, emotion_s, conf_s, err = capture_opencv_frame_and_average()
            if err:
                if err == "Capture cancelled by user.":
                    st.warning("Action cancelled by user.")
                else:
                    st.error(f"❌ Camera Error: {err}")
            else:
                captured_image = img
                stabilized_emotion = emotion_s
                stabilized_confidence = conf_s
                trigger_analysis = True

# TAB 2: Streamlit Browser Camera (Modified with Hardware Lock Safe Checkbox)
with tab2:
    st.markdown("### Capture using Web Browser Camera")
    st.write("Ideal if OpenCV fails. Uses browser prompts. Note: Does not support multi-frame stabilization but benefits from the fallback detection chain.")
    
    st.info("💡 **Hardware Lock:** You must check the box below to turn on the browser camera. "
            "If you want to use the 'System Camera' tab, make sure this checkbox is unchecked first.")

    enable_browser_cam = st.checkbox("🔌 Connect to Browser Camera")

    if enable_browser_cam:
        browser_img = st.camera_input("Snapshot")
        if browser_img is not None:
            pil_img = Image.open(browser_img)
            captured_image = np.array(pil_img)
            
            with st.spinner("Analyzing expression (Using Multi-Backend Fallback)..."):
                mood_p_vec, backend_or_err = analyze_emotion_core(captured_image, enforce_detection=True)
                if mood_p_vec is not None:
                    trigger_analysis = True
                    stabilized_emotion = max(mood_p_vec, key=mood_p_vec.get)
                    stabilized_confidence = mood_p_vec[stabilized_emotion]
                    st.session_state['detected_backend'] = backend_or_err
                else:
                    st.warning(f"Analysis failed: {backend_or_err}")


# TAB 3: File Upload
with tab3:
    st.markdown("### Upload an Image")
    st.write("Upload a clear photo of your face (JPG/PNG). Image will be automatically resized for fast detection.")
    
    uploaded_file = st.file_uploader("Choose face image...", type=["jpg", "jpeg", "png"])
    if uploaded_file is not None:
        pil_img = Image.open(uploaded_file)
        captured_image = np.array(pil_img)
        
        with st.spinner("Analyzing expression (Using Multi-Backend Fallback)..."):
            mood_p_vec, backend_or_err = analyze_emotion_core(captured_image, enforce_detection=True)
            if mood_p_vec is not None:
                trigger_analysis = True
                stabilized_emotion = max(mood_p_vec, key=mood_p_vec.get)
                stabilized_confidence = mood_p_vec[stabilized_emotion]
                st.session_state['detected_backend'] = backend_or_err
            else:
                st.warning(f"Analysis failed: {backend_or_err}")


# ==========================================
# Main Processing Logic
# ==========================================
if trigger_analysis and captured_image is not None and stabilized_emotion is not None:
    st.markdown("---")
    st.image(captured_image, caption="Analyzed Image Frame", width=400)
    
    mood_details = MOOD_MAPPINGS.get(stabilized_emotion.lower(), MOOD_MAPPINGS["neutral"])
    
    # Celebrate success!
    st.balloons()
    
    # Get successful detection backend
    successful_backend = st.session_state.get('detected_backend', 'unknown').upper()
    
    # Display results with premium cards formatting
    st.markdown(
        f"""
        <div class="result-section" style="background: {mood_details['bg_gradient']};">
            <div class="emotion-display">{mood_details['emoji']}</div>
            <div class="detected-mood">Detected Mood: {stabilized_emotion} ({stabilized_confidence:.1f}%)</div>
            <div style="font-size: 0.9rem; opacity: 0.85; margin-top: -0.5rem; margin-bottom: 1.5rem; font-weight: 500;">
                Face detected via: <span style="background: rgba(255,255,255,0.2); padding: 2px 8px; border-radius: 4px;">{successful_backend}</span>
            </div>
            <div class="playlist-desc">{mood_details['description']}</div>
            <a class="music-btn" href="{get_youtube_url(mood_details['search_query'])}" target="_blank">
                🎵 Open {mood_details['playlist_name']} on YouTube
            </a>
        </div>
        """,
        unsafe_allow_html=True
    )

# Close main container card
st.markdown('</div>', unsafe_allow_html=True)