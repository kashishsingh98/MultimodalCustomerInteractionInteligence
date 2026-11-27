import base64
import json
from pathlib import Path

from src.llm_manager import llm
from src.logger import logger


class AudioProcessor:
    """
    Processes audio files using OpenAI's audio-capable model.
    """

    def process_audio(
        self,
        file_path: str,
        prompt: str,
        response_schema,
    ):

        file_path = Path(file_path)

        if not file_path.exists():
            raise FileNotFoundError(
                f"{file_path} does not exist."
            )

        logger.info(f"Started processing audio: {file_path.name}")

        # --------------------------------------------------
        # Read Audio File
        # --------------------------------------------------

        with open(file_path, "rb") as audio_file:
            audio_bytes = audio_file.read()

        audio_b64 = base64.b64encode(audio_bytes).decode("utf-8")

        logger.info("Audio file encoded successfully.")

        # --------------------------------------------------
        # Build OpenAI Messages
        # --------------------------------------------------

        messages = [
            {
                "role": "user",
                "content": [
                    {
                        "type": "input_audio",
                        "input_audio": {
                            "data": audio_b64,
                            "format": file_path.suffix.replace(".", ""),
                        },
                    },
                    {
                        "type": "text",
                        "text": prompt,
                    },
                ],
            }
        ]

        # --------------------------------------------------
        # Invoke LLM
        # --------------------------------------------------

        response = llm.audio_completion(messages)

        logger.info("Received response from LLM.")

        raw_response = response["content"]

        data = json.loads(raw_response)

        # --------------------------------------------------
        # Normalize Response Keys
        # --------------------------------------------------

        normalized_data = {
            "customer_name": data.get("customer_name") or data.get("Customer Name"),
            "issue_category": data.get("issue_category") or data.get("Issue Category"),
            "summary": data.get("summary") or data.get("Summary"),
            "resolution": data.get("resolution") or data.get("Resolution"),
            "sentiment": data.get("sentiment") or data.get("Sentiment"),
        }

        # --------------------------------------------------
        # Validate Structured Output
        # --------------------------------------------------

        parsed_response = response_schema.model_validate(normalized_data)

        logger.info(f"Successfully processed: {file_path.name}")

        return parsed_response


audio_processor = AudioProcessor()