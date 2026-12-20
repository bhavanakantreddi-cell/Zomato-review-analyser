
import requests

def analyse_review(review):

    prompt = f"""
    Analyse this restaurant review:

    {review}

    Classify the sentiment into exactly one category:

    1. Positive - Only positive feedback.
    2. Negative - Only negative feedback.
    3. Mixed - Contains both positive and negative feedback.

    Important:
    - If a review contains both positive and negative opinions,
      classify it as Mixed.
    - Consider the complete review.

    Give your answer in this format:

    Sentiment: Positive/Negative/Mixed
    Explanation: Brief explanation.
    """

    try:
        response = requests.post(
            "http://localhost:11434/api/generate",
            json={
                "model": "qwen2.5:3b",
                "prompt": prompt,
                "stream": False
            },
            timeout=120
        )

        response.raise_for_status()

        result = response.json()

        return result["response"]

    except requests.exceptions.RequestException as e:
        return f"Ollama connection error: {e}"
