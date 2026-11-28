import sys
import openai
from os import getenv

# Ensure UTF-8 encoding for standard output
import io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

# Check if the environment variable is correctly set
api_key = getenv("OPENAI_KEY")
if not api_key:
    raise ValueError("Environment variable OPENAI_KEY not set")

openai.api_key = api_key


models = openai.Model.list()
available_models = [model['id'] for model in models['data']]
print(f"Available models: {available_models}")


# Function to sanitize content and ensure it's ASCII
def sanitize_content(content):
    sanitized = content.encode('ascii', 'ignore').decode('ascii')
    print(f"Sanitized content: {sanitized}")
    return sanitized

content = 'Say Hello'
sanitized_content = sanitize_content(content)

try:
    response = openai.ChatCompletion.create(
        model="gpt-3.5-turbo",
        messages=[
            {"role": "user", "content": sanitized_content},
        ],
        max_tokens=300,
    )
    answer = response['choices'][0]['message']['content']
    print("Answer")
    print(answer)
except UnicodeEncodeError as e:
    print(f"Encoding error: {e}")
except Exception as e:
    print(f"An error occurred: {e}")
