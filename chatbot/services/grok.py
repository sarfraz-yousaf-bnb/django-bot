from groq import Groq
from ..prompts import SYSTEM_PROMPT_GROQ

def generate_response_groq(prompt, api_key):
    """
    Generate a response using the Groq API.

    Args:
        prompt (str): The user message to send to Groq.
        api_key (str): API key for authentication.

    Returns:
        dict: A dictionary containing the response and model used.
    """
    client = Groq(api_key=api_key)
    MAX_INPUT_BYTES = 4000
    MAX_TOKENS = 512

    # Trim the user input
    trimmed_msg = prompt.encode('utf-8')[:MAX_INPUT_BYTES].decode('utf-8', 'ignore')

    try:
        response = client.chat.completions.create(
            model="groq/compound-mini",
            messages=[
                {
                    "role": "system",
                    "content": SYSTEM_PROMPT_GROQ
                },
                {
                    "role": "user",
                    "content": trimmed_msg
                }
            ],
            temperature=0.7,
            max_tokens=MAX_TOKENS,
            stream=False
        )
        return {
            "response": response.choices[0].message.content,
            "model": "groq/compound-mini"
        }
    except Exception as e:
        if "rate_limit_exceeded" in str(e).lower():
            return {
                "response": "Groq Error: Rate limit reached. Please wait a minute.",
                "model": "error"
            }
        return {
            "response": f"Groq Error: {str(e)}",
            "model": "error"
        }