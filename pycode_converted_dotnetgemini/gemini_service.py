import google.generativeai as genai
from google.generativeai.types import GenerationConfig

class GeminiService:
    def __init__(self, api_key: str):
        genai.configure(api_key=api_key)
        self.model = genai.GenerativeModel('gemini-2.5-flash')
        self.chat_session = None

    def start_chat(self):
        """Starts a new chat session."""
        self.chat_session = self.model.start_chat()

    async def send_message_async(self, user_message: str) -> str:
        """
        Sends a message to the Gemini API and returns the response.
        If no chat session exists, it starts one.
        """
        if self.chat_session is None:
            self.start_chat()

        try:
            response = await self.chat_session.send_message_async(user_message)
            return response.text
        except Exception as e:
            print(f"[Error]: Could not send message. {e}")
            return "No response received."
