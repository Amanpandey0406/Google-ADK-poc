import os
import google.generativeai as genai
from dotenv import load_dotenv

class GeminiService:
    """
    A service class to interact with the Google Gemini API.
    It handles starting chat sessions and sending messages.
    """
    def __init__(self, api_key: str):
        """
        Initializes the GeminiService with the provided API key.

        Args:
            api_key: Your Google Gemini API key.
        """
        genai.configure(api_key=api_key)
        # Initialize the GenerativeModel with the 'gemini-2.5-flash' model
        self.model = genai.GenerativeModel('gemini-2.5-flash')
        self.chat_session = None

    def send_message(self, user_message: str) -> str:
        """
        Sends a user message to the Gemini API and returns the model's response.
        Manages the chat session, starting a new one if necessary.

        Args:
            user_message: The message from the user.

        Returns:
            The text response from the Gemini model, or an error message.
        """
        # Start a new chat session if one doesn't exist
        if self.chat_session is None:
            self.chat_session = self.model.start_chat()
        
        try:
            # Send the message and get the response
            response = self.chat_session.send_message(user_message)
            # Return the text content of the response, or a default message if no text
            return response.text or "No response received."
        except Exception as e:
            # Return an error message if an exception occurs during the API call
            return f"[Error]: {e}"

def main():
    """
    Main function to run the Gemini chatbot application.
    It handles API key loading, service initialization, and user interaction loop.
    """
    # Load environment variables from a .env file
    load_dotenv()
    # Get the Gemini API key from environment variables
    api_key = os.getenv("GEMINI_API_KEY")

    # Validate the API key
    if not api_key or api_key == "YOUR_API_KEY_HERE":
        print("Error: Please set your GEMINI_API_KEY in the .env file.")
        return

    # Initialize the GeminiService
    gemini_service = GeminiService(api_key)

    print("--- Gemini Chatbot ---")
    print("Type 'exit' to quit.")
    print()

    # Main interaction loop
    while True:
        # Prompt the user for input
        user_input = input("You: ")

        # Exit the loop if the user enters an empty string or 'exit'
        if not user_input or user_input.lower() == "exit":
            break

        # Print the "Gemini: " prefix and ensure it stays on the same line
        print("Gemini: ", end="", flush=True)
        # Send the user's message to the Gemini service and print the response
        response = gemini_service.send_message(user_input)
        print(response)
        print() # Print an extra newline for better readability between turns

    print("Goodbye!")

if __name__ == "__main__":
    main()
