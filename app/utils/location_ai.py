import openai
import os

openai.api_key = os.getenv("OPENAI_API_KEY")


async def extract_location_from_text(message: str) -> str:
    """
    Returns a short location name extracted by GPT.
    Example: "Jaflong bridge, Sylhet"
    """
    prompt = f"""
    Extract ONLY the location from this emergency message.
    If no location exists, return "NONE".

    Message:
    {message}
    """

    response = openai.ChatCompletion.create(
        model="gpt-4.1-mini",
        messages=[{"role": "user", "content": prompt}]
    )

    return response["choices"][0]["message"]["content"].strip()
