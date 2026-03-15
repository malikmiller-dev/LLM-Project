import argparse
import os
from dotenv import load_dotenv
from google import genai
from google.genai import types
from config import SYSTEM_PROMPT
from call_function import available_functions, call_function

load_dotenv()

def get_args():
    parser = argparse.ArgumentParser()
    parser.add_argument("user_prompt", type=str, help="user prompt")
    parser.add_argument("--verbose", action="store_true", help="Enable verbose output")
    return parser.parse_args()

def api_key_details():
    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        raise RuntimeError("API Key not found")
    client = genai.Client(api_key=api_key)
    return client

def model_run(client, messages):
    response = client.models.generate_content(
        model='gemini-2.5-pro',
        contents=messages,
        config=types.GenerateContentConfig(tools=[available_functions],
                                           system_instruction=SYSTEM_PROMPT, temperature=0)
    )
    return response

def context_role():
    args = get_args()
    messages = [types.Content(role="user", parts=[types.Part(text=args.user_prompt)])]
    return messages


def get_metadata(response):
    if not response.usage_metadata:
        raise RuntimeError("Gemini API response not working")
    meta_response_token = response.usage_metadata.prompt_token_count
    meta_response_candidates = response.usage_metadata.candidates_token_count
    if get_args().verbose:
        print('\n'f'User prompt: {get_args().user_prompt}')
        print('\n'f'Prompt tokens: {meta_response_token}')
        print('\n'f'Response tokens: {meta_response_candidates}')

    return meta_response_candidates, meta_response_token


def main():
    client = api_key_details()
    messages = context_role()
    for _ in range(20):
        response = model_run(client, messages)
        get_metadata(response)
        for candidate in response.candidates:
            messages.append(candidate.content)
        function_responses = []
        if not response.function_calls:
            print(f"Final response: {response.text}")
            return
        for function_call in response.function_calls:
            result = call_function(function_call, get_args().verbose)
            if (
                    not result.parts
                    or not result.parts[0].function_response
                    or not result.parts[0].function_response.response
            ):
                raise RuntimeError(f"Empty function response for {function_call.name}")
            if get_args().verbose:
                print(f"-> {result.parts[0].function_response.response}")
            function_responses.append(result.parts[0])
        messages.append(types.Content(role="user", parts=function_responses))
    print("Maximum iterations reached without a final response")


if __name__ == "__main__":
    main()
