from openai import OpenAI
from ..prompts import SYSTEM_PROMPT_OPENAI

def generate_response_openai(prompt, api_key):
    """
    Generate a response using the OpenAI API.

    Args:
        prompt (str): The user message to send to OpenAI.
        api_key (str): API key for authentication.

    Returns:
        dict: A dictionary containing the response and model used.
    """
    client = OpenAI(api_key=api_key)
    try:
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {
                    "role": "system",
                    "content": SYSTEM_PROMPT_OPENAI
                },
                {
                    "role": "user",
                    "content": prompt
                }
            ],
        )
        return {
            "response": response.choices[0].message.content,
            "model": "openai-sdk"
        }
    except Exception as e:
        error_message = e.message if hasattr(e, 'message') else str(e)
        return {
            "response": f"OpenAI Error: {str(error_message)}",
            "model": "error"
        }