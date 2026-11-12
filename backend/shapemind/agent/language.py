import re

from lingua import Language as Lingua, LanguageDetectorBuilder

from shapemind.present.texts import Language

LINGUA = {"en": Lingua.ENGLISH, "de": Lingua.GERMAN, "fr": Lingua.FRENCH}
DETECTOR = LanguageDetectorBuilder.from_languages(*LINGUA.values()).build()
MIN_WORDS = 3  # shorter answers ("R ≈ 3,61") are not judged: too little text
MIN_CONFIDENCE = 0.5  # below this, lingua is fairly sure it is another language


def in_language(text: str, language: Language) -> bool:
    """False only when lingua is confident the text is in another of our three languages."""
    words = re.findall(r"[^\W\d_]{2,}", text)  # letters only: numbers and ≈ don't count
    if len(words) < MIN_WORDS:
        return True
    return (
        DETECTOR.compute_language_confidence(text, LINGUA[language]) >= MIN_CONFIDENCE
    )
