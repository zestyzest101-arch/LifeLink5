TRANSLATIONS = {
    "Dashboard": "முகப்பு",
    "Food Assistance": "உணவு உதவி",
    "Education Support": "கல்வி உதவி",
    "Healthcare": "சுகாதார உதவி",
    "Volunteer Network": "தன்னார்வலர் வலையமைப்பு",
    "NGO Directory": "தொண்டு நிறுவனம் பட்டியல்",
    "Events": "நிகழ்வுகள்",
    "My Requests": "எனது கோரிக்கைகள்",
    "Notifications": "அறிவிப்புகள்",
    "Impact Dashboard": "சமூக தாக்கம்",
    "LifeLink AI": "லைஃப்லிங்க் AI",
    "Account": "கணக்கு",
}
def tr(text, language="English"):
    return TRANSLATIONS.get(text, text) if language == "தமிழ்" else text
