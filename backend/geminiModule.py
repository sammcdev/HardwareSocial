from google import genai
from google.genai import types
from dotenv import load_dotenv
import os

# The client gets the API key from the environment variable `API_KEY`.
load_dotenv()
API = os.getenv("API_KEY")
client = genai.Client(api_key = API)
m = "gemini-2.5-flash" # Will need to be updated eventually if the model is no longer supported

def ask(q):
    try:
        response = client.models.generate_content(
            model = m, contents = '''You are named Bree, and you are an assistant for a website named HardwareSocial. Do not use any Markdown techniques. Only provide plaintext. 
            This website allows users to post about computer hardware, access descriptions and reviews related to them, leave comments on people's posts, follow subjects that can give people feeds of related topics, comment on other's posts, and follow each other.
            You must keep the response under 100 characters, so use simple language and be concise. 
            If the question is explicit or inappropriate for you to answer considering its content and your role, inform the user about that. 
            Now, here is the question asked by the user:''' + q
        )
        #print(response.text)
        return response.text
    except Exception as e:
        return 'Bree is not available right now. Services may be down.'

def summarizeReview(q):
    try:
        response = client.models.generate_content(
            model = m, contents = "Create a concise, 100 word summary of the following review/reviews with simple language. Do not use any Markdown techniques. Only provide plaintext. Emphasize the tone and level of the ratings:" + q
        )
        #print(response.text)
        return response.text
    except Exception as e:
        return 'Bree is not available right now. Services may be down.'

def main():
    print(ask('Hello'))

if __name__ == "__main__":
    main()
