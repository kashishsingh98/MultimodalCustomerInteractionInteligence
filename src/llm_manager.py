from openai import OpenAI

from src.config import config
from src.retry_handler import retry
from src.cost_tracker import cost_tracker
from src.logger import logger
from src.rate_limiter import rate_limiter


class LLMManager:
    """
    Centralized OpenAI inference manager.

    All interactions with OpenAI should go through this class.
    """

    def __init__(self):
        self.client = OpenAI(api_key=config.OPENAI_API_KEY)

    # ==========================================================
    # TEXT COMPLETION
    # ==========================================================

    @retry
    def chat_completion(
        self,
        system_prompt: str,
        user_prompt: str,
        response_format=None,
    ):
        """
        Performs a standard text completion.
        """

        messages = [
            {
                "role": "system",
                "content": system_prompt,
            },
            {
                "role": "user",
                "content": user_prompt,
            },
        ]

        rate_limiter.wait_if_needed()

        logger.info("Starting text completion request.")

        # --------------------------------------------------
        # Structured Output
        # --------------------------------------------------

        if response_format:

            response = self.client.responses.parse(
                model=config.MODELS["document_model"],
                input=messages,
                text_format=response_format,
            )

            content = response.output_parsed

        # --------------------------------------------------
        # Normal Text Output
        # --------------------------------------------------

        else:

            response = self.client.responses.create(
                model=config.MODELS["document_model"],
                input=messages,
                temperature=config.MODELS["temperature"],
                max_output_tokens=config.MODELS["max_tokens"],
            )

            content = response.output_text

        usage = response.usage

        cost = cost_tracker.calculate_cost(
            input_tokens=usage.input_tokens,
            output_tokens=usage.output_tokens,
        )

        logger.info(
            f"Model={config.MODELS['document_model']} | "
            f"Input Tokens={cost['input_tokens']} | "
            f"Output Tokens={cost['output_tokens']} | "
            f"Total Cost={cost['total_cost']} {cost['currency']}"
        )

        return {
            "success": True,
            "content": content,
            "usage": cost,
            "model": config.MODELS["document_model"],
        }

    # ==========================================================
    # AUDIO COMPLETION
    # ==========================================================

    @retry
    def audio_completion(
        self,
        messages,
    ):
        """
        Performs an audio completion request.

        Parameters
        ----------
        messages : list
            OpenAI Chat Completion messages containing
            input_audio + prompt.

        Returns
        -------
        dict
            Standardized response object.
        """

        rate_limiter.wait_if_needed()

        logger.info("Starting audio completion request.")

        response = self.client.chat.completions.create(
            model="gpt-audio-1.5",
            temperature=0,
            messages=messages,
        )

        usage = response.usage

        cost = cost_tracker.calculate_cost(
            input_tokens=usage.prompt_tokens,
            output_tokens=usage.completion_tokens,
        )

        logger.info(
            f"Model=gpt-audio-1.5 | "
            f"Input Tokens={cost['input_tokens']} | "
            f"Output Tokens={cost['output_tokens']} | "
            f"Total Cost={cost['total_cost']} {cost['currency']}"
        )

        return {
            "success": True,
            "content": response.choices[0].message.content,
            "usage": cost,
            "model": "gpt-audio-1.5",
        }


llm = LLMManager()