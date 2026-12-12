"""The Gemini call (Module 1). The tracing and the error type are given; call_gemini() is yours to fill.

handler.py calls call_gemini(message_text, system_instruction) for every message, and shows the
reply and the token counts under the answer in the chat page.
"""

import logging
import os
import time

from dotenv import load_dotenv
from google import genai
from google.genai import types
from langsmith import traceable
from tenacity import retry, stop_after_attempt, wait_exponential, RetryError, before_sleep_log

load_dotenv()  # the keys come from .env; never print them

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(name)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)
logging.getLogger("httpx").setLevel(logging.WARNING)
logging.getLogger("httpcore").setLevel(logging.WARNING)

MODEL_NAME = "gemini-3.5-flash-lite"


class GeminiAPIError(Exception):
    """Raised when Gemini still fails after the retries. handler.py turns it into a friendly reply."""


@retry(
    stop=stop_after_attempt(3),
    wait=wait_exponential(multiplier=1, min=1, max=4),
    before_sleep=before_sleep_log(logger, logging.INFO)
)
def _call_with_retry(message_text: str, system_instruction: str, api_key: str):
    """Helper function that makes the actual Gemini API call with retry logic.
    
    This function is decorated with @retry so tenacity automatically retries on any exception.
    The retry decorator must be on this helper (not on call_gemini) because @traceable
    needs to be the outermost decorator to capture the full execution.
    
    Args:
        message_text: The user's message
        system_instruction: System instruction for Gemini
        api_key: API key for authentication
        
    Returns:
        The response object from Gemini with .text and .usage_metadata
        
    Raises:
        Any exception from the API call (which triggers retry)
    """
    logger.info(f"Calling Gemini API (model: {MODEL_NAME})")
    
    # Create the client and make the call
    client = genai.Client(api_key=api_key)
    response = client.models.generate_content(
        model=MODEL_NAME,
        contents=message_text,
        config=types.GenerateContentConfig(system_instruction=system_instruction)
    )
    
    return response


# Given: LangSmith records each call as an AI step, with its model, tokens and cost.
# It reads the token counts from the "usage_metadata" in the dict you return.
@traceable(run_type="llm", name="gemini_call",
           metadata={"ls_provider": "google_genai", "ls_model_name": MODEL_NAME})
def call_gemini(message_text: str, system_instruction: str) -> dict:
    """Ask Gemini one question and return its answer with the real token counts.

    Use genai.Client(api_key=os.getenv("GEMINI_API_KEY")) and client.models.generate_content(), with
    model=MODEL_NAME, contents=message_text and
    config=types.GenerateContentConfig(system_instruction=system_instruction).

    If a call fails, try again: at most 3 attempts in all, waiting a little longer each time
    (for example with tenacity: stop_after_attempt(3), wait_exponential(multiplier=1, min=1, max=4)).
    If all 3 attempts fail, raise GeminiAPIError with a short message.

    Return a dict with:
    - reply: the answer's text ("" if there is none);
    - usage_metadata: {"input_tokens", "output_tokens", "total_tokens"}, read from the response's
      usage_metadata (prompt_token_count, candidates_token_count, total_token_count);
    - duration: the seconds the call took, including any retries.
    """
    # Get the API key from environment
    api_key = os.getenv("GEMINI_API_KEY")
    
    # Measure total duration including any retry attempts
    start_time = time.time()
    
    try:
        # Call the helper function which has retry logic
        response = _call_with_retry(message_text, system_instruction, api_key)
        
    except RetryError as e:
        # All 3 attempts failed - convert to GeminiAPIError for handler.py
        duration = time.time() - start_time
        logger.error(f"Gemini API failed after 3 attempts (took {duration:.2f}s)")
        raise GeminiAPIError("Gemini API unavailable after 3 attempts")
    
    # Calculate total duration
    duration = time.time() - start_time
    
    # Extract the reply text (use empty string if missing)
    reply = getattr(response, "text", "")
    
    # Extract token counts from usage_metadata
    usage = response.usage_metadata
    
    # Build the result dict with the structure LangSmith expects
    result = {
        "reply": reply,
        "usage_metadata": {
            "input_tokens": usage.prompt_token_count,
            "output_tokens": usage.candidates_token_count,
            "total_tokens": usage.total_token_count
        },
        "duration": duration
    }
    
    logger.info(f"Gemini call successful: {result['usage_metadata']['total_tokens']} tokens in {duration:.2f}s")
    
    return result
