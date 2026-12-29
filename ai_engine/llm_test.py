import os
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI

load_dotenv()

def test_gemini_connection():
    """
    Verifies that the Gemini API key is valid and returns a simple LLM response.
    """
    api_key = os.getenv("GOOGLE_API_KEY")
    if not api_key:
        raise ValueError("GOOGLE_API_KEY environment variable not found in .env file.")

    # Using explicit models/ prefix or current stable model alias
    llm = ChatGoogleGenerativeAI(
        model="models/gemini-3.8-flash", 
        google_api_key=api_key
    )
    response = llm.invoke("Hello! Confirm that the DocuMind backend pipeline is active.")
    return response.content

if __name__ == "__main__":
    try:
        output = test_gemini_connection()
        print("\n[SUCCESS] Gemini API Response:")
        print(output)
    except Exception as e:
        print(f"\n[ERROR] Gemini API test failed: {e}")