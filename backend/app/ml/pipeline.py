"""Orchestrates NLP + CV processing per listing on ingest."""
from typing import Optional
from app.ml.nlp_extractor import extract_tags
from app.ml.cv_labeler import label_image


async def process_listing(
    title: str,
    description: Optional[str],
    image_urls: list,
) -> dict:
    """
    Run NLP extraction and CV labeling for a listing.

    Returns:
        dict with 'extracted_tags' and 'cv_labels'
    """
    tags = extract_tags(title, description)

    cv_labels = []
    if image_urls:
        cv_labels = await label_image(image_urls[0])

    return {
        "extracted_tags": tags,
        "cv_labels": cv_labels,
    }
