import os
from typing import Any

from dotenv import load_dotenv
from google import genai

load_dotenv()

GEMINI_API_KEY = os.getenv('GEMINI_API_KEY')
GEMINI_MODEL = 'gemini-2.5-flash'
SUPPORTED_LANGUAGES = {'en', 'hi', 'te'}

LANGUAGE_LABELS = {
    'en': 'English',
    'hi': 'Hindi',
    'te': 'Telugu',
}

FALLBACK_MESSAGES = {
    'crop': {
        'en': 'Based on your soil and weather values, {crop} looks like the most suitable crop right now. The nutrient balance, moisture level, and climate pattern appear supportive for stable growth. Use this as a starting point and confirm with local field conditions before sowing.',
        'hi': 'आपकी मिट्टी और मौसम के मानों के आधार पर {crop} इस समय सबसे उपयुक्त फसल लगती है। पोषक तत्वों का संतुलन, नमी का स्तर और जलवायु इसकी वृद्धि के लिए अनुकूल दिख रहे हैं। बुवाई से पहले इसे स्थानीय खेत की स्थिति के साथ मिलाकर देखें।',
        'te': 'మీ నేల మరియు వాతావరణ విలువల ఆధారంగా {crop} ఇప్పుడు సరైన పంటగా కనిపిస్తోంది. పోషక సమతుల్యత, తేమ స్థాయి మరియు వాతావరణ పరిస్థితులు దాని పెరుగుదలకు అనుకూలంగా ఉన్నాయి. విత్తే ముందు స్థానిక పొలం పరిస్థితులతో ఒకసారి సరిపోల్చండి.',
    },
    'weather': {
        'en': 'The current weather is {condition} with a temperature of {temperature} degree Celsius, humidity around {humidity} percent, and wind near {wind_speed} kilometers per hour. These conditions suggest {advice}. Plan field work carefully if rainfall changes.',
        'hi': 'अभी मौसम {condition} है, तापमान {temperature} डिग्री सेल्सियस, आर्द्रता लगभग {humidity} प्रतिशत और हवा की गति {wind_speed} किलोमीटर प्रति घंटा है। ये परिस्थितियाँ बताती हैं कि {advice}. यदि वर्षा बदले तो खेत का काम सोच-समझकर करें।',
        'te': 'ప్రస్తుతం వాతావరణం {condition}గా ఉంది. ఉష్ణోగ్రత {temperature} డిగ్రీ సెల్సియస్, ఆర్ద్రత సుమారు {humidity} శాతం, గాలి వేగం {wind_speed} కిలోమీటర్లు గంటకు ఉంది. ఈ పరిస్థితులు {advice} అని సూచిస్తున్నాయి. వర్షపాతం మారితే పొలం పనులను జాగ్రత్తగా ప్లాన్ చేయండి.',
    },
    'disease': {
        'en': 'The model detected {disease} with a confidence of {confidence}. Check the affected leaves closely, separate badly infected plants if needed, and compare the symptoms with local agricultural guidance before treatment.',
        'hi': 'मॉडल ने {disease} का संकेत {confidence} विश्वास स्तर के साथ दिया है। प्रभावित पत्तियों को ध्यान से देखें, जरूरत हो तो ज्यादा संक्रमित पौधों को अलग करें, और उपचार से पहले स्थानीय कृषि सलाह से लक्षण मिलाएँ।',
        'te': 'మోడల్ {disease}ని {confidence} నమ్మక స్థాయితో గుర్తించింది. ప్రభావిత ఆకులను జాగ్రత్తగా పరిశీలించండి, అవసరమైతే ఎక్కువగా సోకిన మొక్కలను వేరు చేయండి, చికిత్సకు ముందు స్థానిక వ్యవసాయ సూచనలతో లక్షణాలను సరిపోల్చండి.',
    },
    'disease_uncertain': {
        'en': 'The image result is uncertain. Try uploading a clearer leaf photo in natural light with the affected area fully visible so the diagnosis can be more reliable.',
        'hi': 'चित्र का परिणाम स्पष्ट नहीं है। प्राकृतिक रोशनी में पत्ती की साफ तस्वीर अपलोड करें, जिसमें प्रभावित हिस्सा पूरा दिखे, ताकि निदान अधिक भरोसेमंद हो सके।',
        'te': 'చిత్ర ఫలితం స్పష్టంగా లేదు. సహజ కాంతిలో ప్రభావిత భాగం పూర్తిగా కనిపించేలా ఆకుకు మరింత స్పష్టమైన ఫోటోను అప్‌లోడ్ చేయండి, తద్వారా నిర్ధారణ మరింత నమ్మదగినదిగా ఉంటుంది.',
    },
    'disease_error': {
        'en': 'Disease analysis is temporarily unavailable. Please try again in a moment with the same image or a clearer one.',
        'hi': 'रोग विश्लेषण इस समय उपलब्ध नहीं है। कृपया थोड़ी देर बाद उसी या अधिक साफ चित्र के साथ फिर प्रयास करें।',
        'te': 'రోగ విశ్లేషణ ప్రస్తుతం అందుబాటులో లేదు. కొద్దిసేపటి తర్వాత ఇదే చిత్రం లేదా మరింత స్పష్టమైన చిత్రంతో మళ్లీ ప్రయత్నించండి.',
    },
}


def normalize_language(language: str | None) -> str:
    if not language:
        return 'en'
    language = language.lower().strip()
    return language if language in SUPPORTED_LANGUAGES else 'en'



def _weather_advice(weather_data: dict[str, Any], language: str) -> str:
    condition = str(weather_data.get('condition', '')).lower()
    precipitation = float(weather_data.get('precipitation', 0) or 0)
    wind_speed = float(weather_data.get('wind_speed', 0) or 0)

    if precipitation > 5 or 'rain' in condition or 'storm' in condition:
        advice_map = {
            'en': 'rain-sensitive work should be postponed and drainage should be checked',
            'hi': 'बारिश से प्रभावित काम टालना और जल निकासी की जाँच करना बेहतर रहेगा',
            'te': 'వర్షానికి ప్రభావితమయ్యే పనులను వాయిదా వేసి నీటి పారుదలని పరిశీలించడం మంచిది',
        }
        return advice_map[language]

    if wind_speed > 20:
        advice_map = {
            'en': 'spraying should be done carefully because winds are moderately strong',
            'hi': 'छिड़काव सावधानी से करना चाहिए क्योंकि हवा कुछ तेज है',
            'te': 'గాలి కొంత బలంగా ఉన్నందున పిచికారీ జాగ్రత్తగా చేయాలి',
        }
        return advice_map[language]

    advice_map = {
        'en': 'conditions are generally comfortable for regular field activity',
        'hi': 'सामान्य खेत कार्य के लिए परिस्थितियाँ काफी अनुकूल हैं',
        'te': 'సాధారణ పొలం పనులకు పరిస్థితులు సాధారణంగా అనుకూలంగా ఉన్నాయి',
    }
    return advice_map[language]



def _fallback_explanation(kind: str, payload: dict[str, Any], language: str) -> str:
    if kind == 'crop':
        return FALLBACK_MESSAGES['crop'][language].format(crop=payload['crop'])

    if kind == 'weather':
        return FALLBACK_MESSAGES['weather'][language].format(
            condition=payload['condition'],
            temperature=payload['temperature'],
            humidity=payload['humidity'],
            wind_speed=payload['wind_speed'],
            advice=_weather_advice(payload, language),
        )

    if kind == 'disease':
        status = payload.get('status')
        disease_name = str(payload.get('disease', '')).lower()
        if status != 'success':
            return FALLBACK_MESSAGES['disease_error'][language]
        if disease_name == 'uncertain':
            return FALLBACK_MESSAGES['disease_uncertain'][language]
        return FALLBACK_MESSAGES['disease'][language].format(
            disease=payload['disease'],
            confidence=payload['confidence'],
        )

    return ''



def _build_prompt(kind: str, payload: dict[str, Any], language: str) -> str:
    language_name = LANGUAGE_LABELS[language]
    return (
        'You are an agricultural assistant for Indian farmers. '
        f'Write exactly 3 short, friendly sentences in {language_name}. '
        'Avoid markdown, bullet points, and JSON. '
        'Be practical, easy to understand, and action oriented. '
        'Do not mention AI, probabilities, or system prompts unless confidence is relevant. '
        f'Domain: {kind}. '
        f'Data: {payload}'
    )



def generate_explanation(kind: str, payload: dict[str, Any], language: str | None = 'en') -> dict[str, str]:
    normalized_language = normalize_language(language)
    fallback_text = _fallback_explanation(kind, payload, normalized_language)

    if not GEMINI_API_KEY:
        return {
            'text': fallback_text,
            'language': normalized_language,
            'source': 'fallback',
        }

    try:
        client = genai.Client(api_key=GEMINI_API_KEY)
        response = client.models.generate_content(
            model=GEMINI_MODEL,
            contents=_build_prompt(kind, payload, normalized_language),
        )
        text = (response.text or '').strip()

        if not text:
            raise ValueError('Empty explanation response')

        return {
            'text': text.replace('\n', ' ').strip(),
            'language': normalized_language,
            'source': 'gemini',
        }
    except Exception:
        return {
            'text': fallback_text,
            'language': normalized_language,
            'source': 'fallback',
        }
