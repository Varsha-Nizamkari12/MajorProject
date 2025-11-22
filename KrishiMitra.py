# KrishiMitra_UI.py
import streamlit as st
from datetime import datetime
import requests
import base64

# ------------------ Backend URL ------------------
BASE_URL = "http://127.0.0.1:8000"  # change if backend deployed elsewhere

# ------------------ Helper (play audio base64) ----------------
def play_audio_b64(audio_b64):
    audio_html = f'<audio autoplay controls><source src="data:audio/mp3;base64,{audio_b64}" type="audio/mp3"></audio>'
    st.markdown(audio_html, unsafe_allow_html=True)

# ------------------ Full Frontend Translation Dictionary ----------------
LANGUAGE_DATA = {
    "English": {
        "code":"en",
        "welcome":"🌾 Welcome to KrishiMitra!",
        "read_aloud":"🔊 Read Aloud",
        "fertilizer":"🌱 Fertilizer Recommendation",
        "enter_crop":"Enter Crop Name (any crop)",
        "soil_type":"Soil Type",
        "get_recommendation":"Get Recommendation",
        "listen_recommendation":"🔊 Listen Recommendation",
        "loan":"🏦 Loan/Subsidy Checker",
        "enter_age":"Enter your age",
        "land_holding":"Land holding (acres)",
        "check_eligibility":"Check Eligibility",
        "listen_eligibility":"🔊 Listen Eligibility",
        "weather":"🌦️ Weather Alerts",
        "todays_date":"Today's Date:",
        "enter_city":"Enter City",
        "check_weather":"Check Weather",
        "listen_weather":"🔊 Listen Weather Alert",
        "calendar":"📅 Crop Calendar",
        "choose_season":"Choose Season",
        "show_calendar":"Show Calendar",
        "listen_calendar":"🔊 Listen Calendar",
        "mandi":"📊 Mandi Prices",
        "refresh_mandi":"Refresh Mandi Prices",
        "footer":"Made with ❤️ for Indian Farmers - KrishiMitra 2.0",
        "error_backend":"Backend not reachable. Please check."
    },
    "Hindi": {
        "code":"hi",
        "welcome":"🌾 कृषि मित्र में आपका स्वागत है!",
        "read_aloud":"🔊 सुनें",
        "fertilizer":"🌱 उर्वरक सिफारिश",
        "enter_crop":"अपनी फसल दर्ज करें",
        "soil_type":"मिट्टी का प्रकार",
        "get_recommendation":"सिफारिश प्राप्त करें",
        "listen_recommendation":"🔊 सिफारिश सुनें",
        "loan":"🏦 ऋण/सब्सिडी जांच",
        "enter_age":"अपनी आयु दर्ज करें",
        "land_holding":"भूमि का क्षेत्र (एकड़ में)",
        "check_eligibility":"पात्रता जाँचें",
        "listen_eligibility":"🔊 पात्रता सुनें",
        "weather":"🌦️ मौसम अलर्ट",
        "todays_date":"आज की तारीख:",
        "enter_city":"शहर दर्ज करें",
        "check_weather":"मौसम जाँचें",
        "listen_weather":"🔊 मौसम अलर्ट सुनें",
        "calendar":"📅 फसल कैलेंडर",
        "choose_season":"ऋतु चुनें",
        "show_calendar":"कैलेंडर दिखाएँ",
        "listen_calendar":"🔊 कैलेंडर सुनें",
        "mandi":"📊 मंडी कीमतें",
        "refresh_mandi":"मंडी कीमतें रिफ्रेश करें",
        "footer":"भारतीय किसानों के लिए ❤️ के साथ बनाया गया - KrishiMitra 2.0",
        "error_backend":"बैकएंड से संपर्क नहीं हो सका। कृपया जांचें।"
    },
    "Telugu": {
        "code":"te",
        "welcome":"🌾 కృషిమిత్రా కు స్వాగతం!",
        "read_aloud":"🔊 విని చూడండి",
        "fertilizer":"🌱 ఎరువు సిఫార్సు",
        "enter_crop":"మీ పంటను నమోదు చేయండి",
        "soil_type":"మట్టి రకం",
        "get_recommendation":"సిఫార్సు పొందండి",
        "listen_recommendation":"🔊 సిఫార్సును వినండి",
        "loan":"🏦 రుణం/సబ్సిడీ తనిఖీ",
        "enter_age":"మీ వయస్సు నమోదు చేయండి",
        "land_holding":"భూమి పరిమాణం (ఎకరాలలో)",
        "check_eligibility":"పాత్రతా తనిఖీ చేయండి",
        "listen_eligibility":"🔊 పార్ధకతను వినండి",
        "weather":"🌦️ వాతావరణ హెచ్చరికలు",
        "todays_date":"ఈరోజు తేదీ:",
        "enter_city":"నగరాన్ని నమోదు చేయండి",
        "check_weather":"వాతావరణాన్ని వెతకండి",
        "listen_weather":"🔊 వాతావరణ హెచ్చరిక వినండి",
        "calendar":"📅 పంట క్యాలెండర్",
        "choose_season":"కాలం ఎంచుకోండి",
        "show_calendar":"క్యాలెండర్ చూపించు",
        "listen_calendar":"🔊 క్యాలెండర్ వినండి",
        "mandi":"📊 మండి ధరలు",
        "refresh_mandi":"మండీ ధరలు రిఫ్రెష్ చేయండి",
        "footer":"భారత రైతులకు ప్రేమతో తయారైంది - KrishiMitra 2.0",
        "error_backend":"బ్యాక్‌ఎండ్ కనెక్ట్ చేయలేకపోయింది. దయచేసి తనిఖీ చేయండి."
    },
    "Kannada": {
        "code":"kn",
        "welcome":"🌾 ಕೃಷಿ ಮಿತ್ರಕ್ಕೆ ಸ್ವಾಗತ!",
        "read_aloud":"🔊 ಕೇಳಿ",
        "fertilizer":"🌱 ರಸಗೊಬ್ಬರ ಶಿಫಾರಸು",
        "enter_crop":"ನಿಮ್ಮ ಬೆಳೆ ನಮೂದಿಸಿ",
        "soil_type":"ಮಣ್ಣು ಪ್ರಕಾರ",
        "get_recommendation":"ಶಿಫಾರಸು ಪಡೆಯಿ",
        "listen_recommendation":"🔊 ಶಿಫಾರಸು ಕೇಳಿ",
        "loan":"🏦 ಸಾಲ/ಸಬ್ಸಿಡಿ ತಪಾಸಣೆ",
        "enter_age":"ನಿಮ್ಮ ವಯಸ್ಸು ನಮೂದಿಸಿ",
        "land_holding":"ಭೂಮಿ (ಏಕರಿನಲ್ಲಿ)",
        "check_eligibility":"ಪಾತ್ರತೆಯನ್ನು ಪರಿಶೀಲಿಸಿ",
        "listen_eligibility":"🔊 पात्रता ಕೇಳಿ",
        "weather":"🌦️ ಹವಾಮಾನ ಎಚ್ಚರಿಕೆ",
        "todays_date":"ಇವತ್ತು ದಿನಾಂಕ:",
        "enter_city":"ನಗರವನ್ನು ನಮೂದಿಸಿ",
        "check_weather":"ಹವಾಮಾನ ಪರಿಶೀಲಿಸಿ",
        "listen_weather":"🔊 ಹವಾಮಾನ ಎಚ್ಚರಿಕೆ ಕೇಳಿ",
        "calendar":"📅 ಬೆಳೆ ದಿನದರ್ಶಿ",
        "choose_season":"ಹಸಿವೆ ಆಯ್ಕೆಮಾಡಿ",
        "show_calendar":"ಕ್ಯಾಲೆಂಡರ್ ತೋರಿಸಿ",
        "listen_calendar":"🔊 ಕ್ಯಾಲೆಂಡರ್ ಕೇಳಿ",
        "mandi":"📊 ಮಂಡಿ ಬೆಲೆಗಳು",
        "refresh_mandi":"ಮಂಡಿ ಬೆಲೆಗಳು ರಿಫ್ರೆಶ್ ಮಾಡಿ",
        "footer":"ಭಾರತೀಯ ರೈತರಿಗೆ ಪ್ರೀತಿ - KrishiMitra 2.0",
        "error_backend":"ಬ್ಯಾಕ್‌ಎಂಡ್ ಸಂಪರ್ಕಗೊಳ್ಳಲಿಲ್ಲ. ದಯವಿಟ್ಟು ಪರಿಶೀಲಿಸಿ."
    },
    "Tamil": {
        "code":"ta",
        "welcome":"🌾 கிருஷிமித்ராவிற்கு வரவேற்கிறோம்!",
        "read_aloud":"🔊 கேளுங்கள்",
        "fertilizer":"🌱 உர பரிந்துரை",
        "enter_crop":"உங்கள் பயிரை உள்ளிடவும்",
        "soil_type":"மண் வகை",
        "get_recommendation":"பரிந்துரையை பெறவும்",
        "listen_recommendation":"🔊 பரிந்துரையை கேளுங்கள்",
        "loan":"🏦 கடன்/தொகை சரிபார்ப்பு",
        "enter_age":"உங்கள் வயதை உள்ளிடவும்",
        "land_holding":"பயிர நிலம் (ஹெக்டேர் / ஏக்கர்)",
        "check_eligibility":"தகுதியை சரி பார்க்கவும்",
        "listen_eligibility":"🔊 தகுதியை கேளுங்கள்",
        "weather":"🌦️ வானிலை எச்சரிக்கை",
        "todays_date":"இன்றைய தேதி:",
        "enter_city":"நகரை உள்ளிடவும்",
        "check_weather":"வானிலை பார்க்கவும்",
        "listen_weather":"🔊 வானிலை எச்சரிக்கை கேளுங்கள்",
        "calendar":"📅 பயிர் நாட்காட்டி",
        "choose_season":"காலம் தேர்ந்தெடுக்கவும்",
        "show_calendar":"நாட்காட்டியை காண்பி",
        "listen_calendar":"🔊 நாட்காட்டி கேளுங்கள்",
        "mandi":"📊 மண்டி விலைகள்",
        "refresh_mandi":"மண்டி விலைகள் புதுப்பிக்கவும்",
        "footer":"இந்திய விவசாயிகளுக்காக மனமார்ந்த உருவாக்கம் - KrishiMitra 2.0",
        "error_backend":"பின்தளத்தை அணுக முடியவில்லை. தயவுசெய்து சரிபார்க்கவும்."
    },
    "Punjabi": {
        "code":"pa",
        "welcome":"🌾 ਕ੍ਰਿਸ਼ੀ ਮਿਤਰ ਵਿੱਚ ਤੁਹਾਡਾ ਸੁਆਗਤ ਹੈ!",
        "read_aloud":"🔊 ਸੁਣੋ",
        "fertilizer":"🌱 ਖਾਦ ਸਿਫਾਰਸ਼",
        "enter_crop":"ਆਪਣਾ ਫਸਲ ਦਾਖਲ ਕਰੋ",
        "soil_type":"ਮਿੱਟੀ ਦੀ ਕਿਸਮ",
        "get_recommendation":"ਸਿਫਾਰਿਸ਼ ਪ੍ਰਾਪਤ ਕਰੋ",
        "listen_recommendation":"🔊 ਸਿਫਾਰਿਸ਼ ਸੁਣੋ",
        "loan":"🏦 ਕਰਜ਼ਾ ਜਾਂ ਸਬਸਿਡੀ ਚੈੱਕਰ",
        "enter_age":"ਆਪਰੀ ਉਮਰ ਦਰਜ ਕਰੋ",
        "land_holding":"ਭੂਮੀ ਰਹਿਤ (ਏਕੜ)",
        "check_eligibility":"ਯੋਗਤਾ ਜਾਂਚੋ",
        "listen_eligibility":"🔊 ਯੋਗਤਾ ਸੁਣੋ",
        "weather":"🌦️ ਮੌਸਮ ਚੇਤਾਵਨੀ",
        "todays_date":"ਅੱਜ ਦੀ ਤਾਰੀਖ:",
        "enter_city":"ਸ਼ਹਿਰ ਦਰਜ ਕਰੋ",
        "check_weather":"ਮੌਸਮ ਜਾਂਚੋ",
        "listen_weather":"🔊 ਮੌਸਮ ਸੁਣੋ",
        "calendar":"📅 ਫਸਲ ਕੈਲੰਡਰ",
        "choose_season":"ਰੁੱਤ ਚੁਣੋ",
        "show_calendar":"ਕੈਲੰਡਰ ਦਿਖਾਓ",
        "listen_calendar":"🔊 ਕੈਲੰਡਰ ਸੁਣੋ",
        "mandi":"📊 ਮੰਡੀ ਮੁੱਲ",
        "refresh_mandi":"ਮੰਡੀ ਮੁੱਲ ਤਾਜ਼ਾ ਕਰੋ",
        "footer":"ਭਾਰਤੀ ਕਿਸਾਨਾਂ ਲਈ ਪਿਆਰ ਨਾਲ ਬਣਾਇਆ - KrishiMitra 2.0",
        "error_backend":"ਬੈਕਐਂਡ ਨਾਲ ਜੁੜਿਆ ਨਹੀਂ ਜਾ ਸਕਿਆ। ਕਿਰਪਾ ਕਰਕੇ ਵੇਰੀਫਾਈ ਕਰੋ।"
    },
    "Bhojpuri": {
        "code":"bho",
        "welcome":"🌾 कृषिमित्र में रउआ स्वागत बा!",
        "read_aloud":"🔊 सुनाईं",
        "fertilizer":"🌱 खाद सिफारिश",
        "enter_crop":"अपना फसल दर्ज करीं",
        "soil_type":"माटी के प्रकार",
        "get_recommendation":"सिफारिश पाईं",
        "listen_recommendation":"🔊 सिफारिश सुनाईं",
        "loan":"🏦 कर्ज/सब्सिडी जांच",
        "enter_age":"अपना उमिर दर्ज करीं",
        "land_holding":"जमीन के माप (एकड़)",
        "check_eligibility":"पात्रता चेक करीं",
        "listen_eligibility":"🔊 पात्रता सुनाईं",
        "weather":"🌦️ मौसम चेतावनी",
        "todays_date":"आज के तारीख:",
        "enter_city":"सहर दरज करीं",
        "check_weather":"मौसम देखीं",
        "listen_weather":"🔊 मौसम सुनाईं",
        "calendar":"📅 फसल कैलेंडर",
        "choose_season":"मौसम चुनें",
        "show_calendar":"कैलेंडर दिखाईं",
        "listen_calendar":"🔊 कैलेंडर सुनाईं",
        "mandi":"📊 मंडी दाम",
        "refresh_mandi":"मंडी दाम रिफ्रेश करीं",
        "footer":"भारतीय किसान खातिर प्यार से बनाया - KrishiMitra 2.0",
        "error_backend":"बैकएंड से जुड़ ना पावल। कृपया चेक करीं।"
    }
}

# ------------------ Sidebar ----------------
st.sidebar.title("🌐 Select Language")
lang_choice = st.sidebar.selectbox("Choose Language:", list(LANGUAGE_DATA.keys()))
strings = LANGUAGE_DATA[lang_choice]
lang_code = strings["code"]

# ------------------ Main UI ----------------
st.title(strings["welcome"])

# ------------------ Welcome Audio ----------------
if st.button("🔊 Listen Welcome"):
    try:
        res = requests.get(f"{BASE_URL}/welcome_audio", params={"lang": lang_code}).json()
        if "audio_b64" in res:
            play_audio_b64(res["audio_b64"])
    except:
        st.error(strings["error_backend"])

# ------------------ Fertilizer ----------------
st.header(strings["fertilizer"])
crop = st.text_input(strings["enter_crop"], "Wheat")
soil = st.selectbox(strings["soil_type"], ["Black", "Red", "Sandy", "Loamy"])

if 'fertilizer_rec' not in st.session_state:
    st.session_state.fertilizer_rec = ""
    st.session_state.fertilizer_audio = ""

if st.button(strings["get_recommendation"]):
    try:
        r = requests.post(f"{BASE_URL}/fertilizer", json={"crop": crop, "soil": soil, "lang": lang_code})
        if r.status_code == 200:
            data = r.json()
            st.session_state.fertilizer_rec = data.get("recommendation","")
            st.session_state.fertilizer_audio = data.get("audio_b64","")
        else:
            st.error(strings["error_backend"])
    except:
        st.error(strings["error_backend"])

if st.session_state.fertilizer_rec:
    st.success(st.session_state.fertilizer_rec)
    if st.button(strings["listen_recommendation"]):
        if st.session_state.fertilizer_audio:
            play_audio_b64(st.session_state.fertilizer_audio)

# ------------------ Loan ----------------
st.header(strings["loan"])
age = st.number_input(strings["enter_age"], 18, 80)
land_holding = st.number_input(strings["land_holding"], 0.1, 100.0, step=0.1)

if 'loan_result' not in st.session_state:
    st.session_state.loan_result = ""
    st.session_state.loan_audio = ""

if st.button(strings["check_eligibility"]):
    try:
        r = requests.post(f"{BASE_URL}/loan", json={"age": age, "land_holding": land_holding, "lang": lang_code})
        if r.status_code == 200:
            data = r.json()
            st.session_state.loan_result = data.get("result","")
            st.session_state.loan_audio = data.get("audio_b64","")
        else:
            st.error(strings["error_backend"])
    except:
        st.error(strings["error_backend"])

if st.session_state.loan_result:
    st.info(st.session_state.loan_result)
    if st.button(strings["listen_eligibility"]):
        if st.session_state.loan_audio:
            play_audio_b64(st.session_state.loan_audio)

# ------------------ Weather ----------------
st.header(strings["weather"])
st.write(f"{strings['todays_date']} {datetime.now().strftime('%d-%m-%Y')}")
city = st.text_input(strings["enter_city"], "Madanapalle")

if 'weather_result' not in st.session_state:
    st.session_state.weather_result = ""
    st.session_state.weather_audio = ""

if st.button(strings["check_weather"]):
    try:
        r = requests.get(f"{BASE_URL}/weather", params={"city": city, "lang": lang_code})
        if r.status_code == 200:
            data = r.json()
            if "error" in data:
                st.error(data["error"])
            else:
                st.session_state.weather_result = data.get("alert_text", f"Temperature: {data.get('temp')}°C")
                st.session_state.weather_audio = data.get("audio_b64","")
        else:
            st.error(strings["error_backend"])
    except:
        st.error(strings["error_backend"])

if st.session_state.weather_result:
    st.success(st.session_state.weather_result)
    if st.button(strings["listen_weather"]):
        if st.session_state.weather_audio:
            play_audio_b64(st.session_state.weather_audio)

# ------------------ Crop Calendar ----------------
st.header(strings["calendar"])
season = st.selectbox(strings["choose_season"], ["Rabi", "Kharif", "Zaid"])

if 'calendar_result' not in st.session_state:
    st.session_state.calendar_result = ""
    st.session_state.calendar_audio = ""

if st.button(strings["show_calendar"]):
    try:
        r = requests.post(f"{BASE_URL}/crop_calendar", json={"season": season, "lang": lang_code})
        if r.status_code == 200:
            data = r.json()
            st.session_state.calendar_result = data.get("result","")
            st.session_state.calendar_audio = data.get("audio_b64","")
        else:
            st.error(strings["error_backend"])
    except:
        st.error(strings["error_backend"])

if st.session_state.calendar_result:
    st.success(st.session_state.calendar_result)
    if st.button(strings["listen_calendar"]):
        if st.session_state.calendar_audio:
            play_audio_b64(st.session_state.calendar_audio)

# ------------------ Mandi Prices ----------------
st.header(strings["mandi"])
if st.button(strings["refresh_mandi"]):
    try:
        r = requests.get(f"{BASE_URL}/mandi", params={"lang": lang_code})
        if r.status_code == 200:
            data = r.json()
            # display translated heading from backend
            st.write(data.get("heading",""))
            st.table(data.get("data",{}))
        else:
            st.error(strings["error_backend"])
    except:
        st.error(strings["error_backend"])

# ------------------ Footer ----------------
st.markdown("---")
st.markdown(strings["footer"])
