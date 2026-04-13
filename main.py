import os
import argparse
from dotenv import load_dotenv
from google import genai
from google.genai import types
from prompts import system_prompt
from functions.call_function import available_functions


def main():
    load_dotenv()
    api_key = os.environ.get("GEMINI_API_KEY")
    client = genai.Client(api_key=api_key)

    parser = argparse.ArgumentParser(description='Chatbot')
    parser.add_argument('user_prompt', type=str, help='User prompt')
    parser.add_argument('--verbose', action='store_true', help='Enable verbose output')
    args = parser.parse_args()

    messages = [types.Content(role="user", parts=[types.Part(text=args.user_prompt)])]

    response = client.models.generate_content(
        model="gemini-2.5-flash", contents=messages,
        config=types.GenerateContentConfig(system_instruction=system_prompt, temperature=0,
                                           tools=[available_functions]),
    )
    if response.usage_metadata is not None:
        prompt_tokens = response.usage_metadata.prompt_token_count
        response_tokens = response.usage_metadata.candidates_token_count
        if args.verbose:
            print(f'User prompt: {args.user_prompt}')
            print(f'Prompt tokens: {prompt_tokens}')
            print(f'Response tokens: {response_tokens}')
        if response.function_calls:
            for func_call in response.function_calls:
                print(f'Calling function: {func_call.name}({func_call.args})')
        else:
            print(f'{response.text}')
    else:
        raise RuntimeError('API request failed please try again later.')

if __name__ == "__main__":
    main()
