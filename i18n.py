"""
i18n.py
Static UI string translations for English / Hindi / Gujarati.

Scope note: this translates the app's own interface text. Scheme
content (names, benefits, documents) stays in English in this demo —
translating ~100+ real scheme records is a data task for later, best
done once with an offline tool (e.g. Argos Translate) and cached in
the database, not done live at request time.
"""

STRINGS = {
    "en": {
        "app_title": "🎓 YojanaSetu",
        "tagline": "Find Gujarat government schemes and scholarships you're eligible for.",
        "income_label": "Annual family income (INR)",
        "marks_label": "Last qualifying exam marks (%)",
        "category_label": "Category",
        "level_label": "Current/target education level",
        "submit": "Find Schemes",
        "eligible_header": "✅ Eligible schemes",
        "ineligible_header": "❌ Not eligible — click to see why",
        "no_results": "No matching schemes found for these details.",
        "benefits": "Benefits",
        "documents": "Documents required",
        "link": "Official link",
        "search_label": "Or search in plain language (e.g. 'scholarship for girl student low income')",
        "search_button": "Smart Search",
        "search_results": "Search results",
    },
    "hi": {
        "app_title": "🎓 योजनासेतु",
        "tagline": "गुजरात सरकार की उन योजनाओं और छात्रवृत्तियों को खोजें जिनके आप पात्र हैं।",
        "income_label": "वार्षिक पारिवारिक आय (रुपये)",
        "marks_label": "पिछली परीक्षा के अंक (%)",
        "category_label": "श्रेणी",
        "level_label": "वर्तमान/लक्षित शिक्षा स्तर",
        "submit": "योजनाएं खोजें",
        "eligible_header": "✅ पात्र योजनाएं",
        "ineligible_header": "❌ अपात्र — कारण देखने के लिए क्लिक करें",
        "no_results": "इन विवरणों के लिए कोई योजना नहीं मिली।",
        "benefits": "लाभ",
        "documents": "आवश्यक दस्तावेज़",
        "link": "आधिकारिक लिंक",
        "search_label": "या सरल भाषा में खोजें (उदाहरण: 'कम आय वाली छात्रा के लिए छात्रवृत्ति')",
        "search_button": "स्मार्ट खोज",
        "search_results": "खोज परिणाम",
    },
    "gu": {
        "app_title": "🎓 યોજનાસેતુ",
        "tagline": "ગુજરાત સરકારની તે યોજનાઓ અને શિષ્યવૃત્તિઓ શોધો જેના માટે તમે પાત્ર છો.",
        "income_label": "વાર્ષિક કુટુંબ આવક (રૂપિયા)",
        "marks_label": "છેલ્લી પરીક્ષાના ગુણ (%)",
        "category_label": "શ્રેણી",
        "level_label": "વર્તમાન/લક્ષ્ય શિક્ષણ સ્તર",
        "submit": "યોજનાઓ શોધો",
        "eligible_header": "✅ પાત્ર યોજનાઓ",
        "ineligible_header": "❌ અપાત્ર — કારણ જોવા ક્લિક કરો",
        "no_results": "આ વિગતો માટે કોઈ યોજના મળી નથી.",
        "benefits": "લાભો",
        "documents": "જરૂરી દસ્તાવેજો",
        "link": "સત્તાવાર લિંક",
        "search_label": "અથવા સરળ ભાષામાં શોધો (ઉદાહરણ: 'ઓછી આવક ધરાવતી વિદ્યાર્થીની માટે શિષ્યવૃત્તિ')",
        "search_button": "સ્માર્ટ શોધ",
        "search_results": "શોધ પરિણામો",
    },
}


def t(lang_code, key):
    return STRINGS.get(lang_code, STRINGS["en"]).get(key, key)
