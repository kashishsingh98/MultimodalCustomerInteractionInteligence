from pathlib import Path

from openai import OpenAI

from src.config import config
from src.llm_manager import llm


class DocumentProcessor:
    """
    Processes PDF documents using OpenAI's multimodal models.
    """

    def process_document(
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

        client = OpenAI(api_key=config.OPENAI_API_KEY)

        uploaded_file = client.files.create(
            file=file_path,
            purpose="user_data",
        )

        user_prompt = [
            {
                "type": "input_file",
                "file_id": uploaded_file.id,
            },
            {
                "type": "input_text",
                "text": prompt,
            },
        ]

        return llm.chat_completion(
            system_prompt="",
            user_prompt=user_prompt,
            response_format=response_schema,
        )


document_processor = DocumentProcessor()