from ..prompts import SYSTEM_PROMPT_SIMPLE, SYSTEM_PROMPT_API
import requests

def generate_response_local(prompt, timeout=1660):
    """
    Generate a response using the local Ollama server.

    Args:
        prompt (str): The user message to send to the local server.
        timeout (int): Timeout for the request in seconds.

    Returns:
        dict: A dictionary containing the response and model used.
    """
    try:
        response = requests.post(
            "http://localhost:11434/api/generate",
            json={
                "model": "llama3",
                "prompt": prompt,
                "system": SYSTEM_PROMPT_SIMPLE,
                "stream": False
            },
            timeout=timeout
        )
        return {
            "response": response.json().get("response", "No response"),
            "model": "llama3-local"
        }
    except requests.exceptions.Timeout:
        return {
            "response": "Local Error: Request timed out. Please check the local server.",
            "model": "timeout"
        }
    except Exception as e:
        return {
            "response": f"Local Error: {str(e)}",
            "model": "error"
        }

def generate_response_api(prompt, api_key, timeout=60):
    """
    Generate a response using the Ollama API.

    Args:
        prompt (str): The user message to send to the API.
        api_key (str): API key for authentication.
        timeout (int): Timeout for the request in seconds.

    Returns:
        dict: A dictionary containing the response and model used.
    """
    try:
        response = requests.post(
            "https://ollama.com/api/generate",
            headers={
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json"
            },
            json={
                "model": "gpt-oss:120b",
                "prompt": prompt,
                "system": SYSTEM_PROMPT_API,
                "stream": False
            },
            timeout=timeout
        )
        return {
            "response": response.json().get("response", "No response"),
            "model": "gpt-oss-api"
        }
    except requests.exceptions.Timeout:
        return {
            "response": "API Error: Request timed out. Please try again later.",
            "model": "timeout"
        }
    except Exception as e:
        return {
            "response": f"API Error: {str(e)}",
            "model": "error"
        }