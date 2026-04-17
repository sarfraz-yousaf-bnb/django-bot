import google.generativeai as genai
from ..prompts import SYSTEM_PROMPT_GEMINI

def generate_response_gemini(prompt, api_key):
    """
    Generate a response using the Gemini API.

    Args:
        prompt (str): The user message to send to Gemini.
        api_key (str): API key for authentication.

    Returns:
        dict: A dictionary containing the response and model used.
    """
    genai.configure(api_key=api_key)
    try:
        model = genai.GenerativeModel(
            model_name="gemini-2.0-flash",
            system_instruction=SYSTEM_PROMPT_GEMINI
        )
        response = model.generate_content(prompt)
        return {
            "response": response.text,
            "model": "gemini-2.0-flash"
        }
    except Exception as e:
        if "limit: 0" in str(e):
            return {
                "response": "Gemini Error: This model is not available for free in your region. Try switching to Groq.",
                "model": "error"
            }
        return {
            "response": f"Gemini Error: {str(e)}",
            "model": "error"
        }