"""NLP extractor using spaCy to parse listing titles and descriptions."""
import re
from typing import Dict, Any, Optional, List

try:
    import spacy
    _nlp = spacy.load("en_core_web_sm")
except Exception:
    _nlp = None

CONDITION_PATTERNS = re.compile(
    r"\b(brand new|new in box|nib|new with tags|nwt|like new|excellent|good|fair|used|worn|damaged|broken|parts only)\b",
    re.IGNORECASE,
)

COLOR_PATTERNS = re.compile(
    r"\b(red|blue|green|black|white|grey|gray|brown|beige|tan|yellow|orange|purple|pink|gold|silver|navy|teal|maroon)\b",
    re.IGNORECASE,
)

SIZE_PATTERNS = re.compile(
    r"\b(\d+[\s]?(?:x|by)[\s]?\d+|(?:XS|S|M|L|XL|XXL|XXXL|\d+(?:\.\d+)?(?:\s*(?:inch|in|cm|mm|ft|kg|lb|oz)s?)))\b",
    re.IGNORECASE,
)

KNOWN_BRANDS = {
    "apple", "samsung", "sony", "lg", "dell", "hp", "lenovo", "ikea", "ashley",
    "nike", "adidas", "lego", "fisher-price", "breville", "kitchenaid", "dyson",
    "dewalt", "stanley", "makita", "bosch", "whirlpool", "ge", "kenmore",
}


def extract_tags(title: str, description: Optional[str] = "") -> Dict[str, Any]:
    """
    Extract structured attributes from listing text.

    Returns:
        dict with keys: brand, item_type, condition, keywords, color, size
    """
    text = f"{title} {description or ''}".strip()

    condition_match = CONDITION_PATTERNS.search(text)
    condition = condition_match.group(0).lower() if condition_match else None

    color_match = COLOR_PATTERNS.search(text)
    color = color_match.group(0).lower() if color_match else None

    size_match = SIZE_PATTERNS.search(text)
    size = size_match.group(0).strip() if size_match else None

    brand = None
    item_type = None
    keywords: List[str] = []

    lower_text = text.lower()
    for b in KNOWN_BRANDS:
        if b in lower_text:
            brand = b
            break

    if _nlp is not None:
        doc = _nlp(title[:500])

        if brand is None:
            for ent in doc.ents:
                if ent.label_ in ("ORG", "PRODUCT"):
                    brand = ent.text.lower()
                    break

        noun_chunks = [chunk.root.text.lower() for chunk in doc.noun_chunks]
        if noun_chunks:
            item_type = noun_chunks[0]
        keywords = list(set(noun_chunks))
    else:
        words = re.findall(r"\b[a-z]{3,}\b", title.lower())
        keywords = words[:10]
        if keywords:
            item_type = keywords[0]

    return {
        "brand": brand,
        "item_type": item_type,
        "condition": condition,
        "keywords": keywords,
        "color": color,
        "size": size,
    }
