import argparse
import os
from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()

def get_args():
    parser = argparse.ArgumentParser()
    parser.add_argument("user_prompt", type=str, help="user prompt")
    parser.add_argument("--verbose", action="store_true", help="Enable verbose output")
    return parser.parse_args()

def api_key_details():
    api_key = os.environ.get("GEMINI_API_KEY")
    client = genai.Client(api_key=api_key)
    if not api_key:
        raise RuntimeError("API Key not found")
    return client

def model_run(client, messages):
    response = client.models.generate_content(
        model='gemini-2.5-pro',
        contents=messages
    )
    return response

def context_role():
    args = get_args()
    messages = [types.Content(role="user", parts=[types.Part(text=args.user_prompt)])]
    return messages


def get_metadata(response):
    if not response.usage_metadata:
        raise RuntimeError("Gemini API response not working")
    response_text = response.text
    meta_response_token = response.usage_metadata.prompt_token_count
    meta_response_candidates = response.usage_metadata.candidates_token_count
    if get_args().verbose:
        print(f'Prompt tokens: {meta_response_token}')
        print(f'Response tokens: {meta_response_candidates}')

    return meta_response_candidates, meta_response_token, response_text


def main():
    client = api_key_details()
    response = model_run(client, context_role())
    _, _, response_text = get_metadata(response)

    print(f'User prompt: {response_text}')


if __name__ == "__main__":
    main()
