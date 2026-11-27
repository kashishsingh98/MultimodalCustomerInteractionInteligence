from src.llm_manager import llm


SYSTEM_PROMPT = """
You are a helpful AI assistant.
"""

USER_PROMPT = """
Explain what a Large Language Model is in exactly three bullet points.
"""


def main():

# # ----------------------------------------------
# # Smoke Test: Rate Limiter
# # Update config.toml with below content:

# # [rate_limit]
# # requests_per_minute = 2
# # tokens_per_minute = 30000
# # ----------------------------------------------
    for i in range(5):

        print(f"\nRequest {i+1}")

        response = llm.chat_completion(
            system_prompt=SYSTEM_PROMPT,
            user_prompt=USER_PROMPT,
        )

        print(response["content"])
# # ----------------------------------------------        

    response = llm.chat_completion(
        system_prompt=SYSTEM_PROMPT,
        user_prompt=USER_PROMPT,
    )

    print("\n" + "=" * 80)
    print("LLM RESPONSE")
    print("=" * 80)

    print(response["content"])

    print("\n" + "=" * 80)
    print("USAGE")
    print("=" * 80)

    print(response["usage"])


if __name__ == "__main__":
    main()


# def test_text_inference():
#     ...
# def test_structured_output():
#     ...
# def test_audio_inference():
#     ...
# def test_document_inference():
#     ...
# def test_rate_limiter():
#     ...    