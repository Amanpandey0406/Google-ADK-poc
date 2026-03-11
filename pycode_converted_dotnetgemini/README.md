# Gemini Chatbot

## Overview
This project is a command-line chatbot application that leverages Google's Gemini API to engage in conversational interactions. It allows users to type messages, send them to the Gemini model, and receive responses in real-time. The application maintains conversation history within a session to provide contextually aware responses.

**Key Features:**
*   **Conversational AI**: Integrates with Google's Gemini API for natural language understanding and generation.
*   **API Key Management**: Securely loads API keys from environment variables using a `.env` file, preventing hardcoding sensitive credentials.
*   **Session Management**: Maintains a continuous chat session for context-aware conversations.
*   **User-Friendly Interface**: Simple command-line interface for easy interaction.
*   **Error Handling**: Includes basic error handling for API communication and configuration issues.

## Architecture
The project follows a simple, modular architecture:

1.  **`gemini_chatbot.py`**: This is the main application script.
    *   It handles loading API keys using `python-dotenv`.
    *   It initializes the `GeminiService`.
    *   It manages the main application loop, taking user input, sending it to the service, and displaying the response.
    *   It provides the user interface elements (prompts, messages).

2.  **`GeminiService` Class**: Encapsulated within `gemini_chatbot.py`, this class is responsible for all interactions with the Gemini API.
    *   It configures the `google-generativeai` library with the provided API key.
    *   It instantiates the chosen Gemini model (`gemini-2.5-flash`).
    *   It manages the chat session (`start_chat` and subsequent message sending).
    *   It handles sending messages and retrieving text responses from the API.

3.  **`.env` File**: (User-managed) This file stores the `GEMINI_API_KEY`.

**Diagram:**

```mermaid
graph TD
    A[User] --> B(Command Line Interface);
    B --> C{gemini_chatbot.py};
    C --> D[GeminiService Class];
    D -- Load API Key --> E(Environment Variable - .env);
    D -- API Call --> F[Google Gemini API];
    F -- Response --> D;
    D --> C;
    C --> B;
    B --> A;
```

## Prerequisites
*   **Python**: Version 3.7 or higher is recommended.
*   **Google Gemini API Key**: You need an API key from Google AI Studio.
    *   Get your API key here: [https://aistudio.google.com/app/apikey](https://aistudio.google.com/app/apikey)

## Installation
1.  **Clone the repository**:
    ```bash
    git clone <repository_url>
    cd dotnetgemini-python # Or the cloned directory name
    ```

2.  **Create a Python virtual environment**:
    ```bash
    python -m venv venv
    ```

3.  **Activate the virtual environment**:
    *   On Windows:
        ```bash
        .\venv\Scripts\activate
        ```
    *   On macOS/Linux:
        ```bash
        source venv/bin/activate
        ```

4.  **Install dependencies**:
    ```bash
    pip install -r requirements.txt
    ```

5.  **Configure API Key**:
    Create a file named `.env` in the root directory of the project (the same directory as `gemini_chatbot.py` and `requirements.txt`) and add your API key:
    ```
    GEMINI_API_KEY=YOUR_API_KEY_HERE
    ```
    Replace `YOUR_API_KEY_HERE` with your actual Gemini API key.

## Usage
1.  Ensure you have followed the **Installation** steps, including setting up the `.env` file.
2.  Run the chatbot script from your activated virtual environment:
    ```bash
    python gemini_chatbot.py
    ```

**Example Interaction:**
```
--- Gemini Chatbot ---
Type 'exit' to quit.

You: Hello, who are you?
Gemini: I am a large language model, trained by Google.

You: What can you do?
Gemini: I can provide information, answer questions, generate creative text formats, and much more. My capabilities are constantly evolving as I learn from new data.

You: exit
Goodbye!
```

## Configuration
The application's configuration is managed through environment variables, loaded from a `.env` file.

### Environment Variables
*   **`GEMINI_API_KEY`**:
    *   **Description**: Your authentication key for accessing the Google Gemini API.
    *   **Required**: Yes.
    *   **Default**: None (Must be provided in `.env`).
    *   **Location**: `.env` file.
    *   **Example**: `GEMINI_API_KEY=AIzaSy..................................
`

## Module Documentation

### Module: `gemini_chatbot.py`

**Purpose**:
This module contains the core logic for the Gemini chatbot application. It includes the `GeminiService` class for interacting with the Google Gemini API and the `main` function which orchestrates the chatbot's user interface and interaction flow.

---

#### Class: `GeminiService`

**Description**:
A service class designed to interact with the Google Gemini API. It handles the initialization of the Gemini model, manages chat sessions, and sends user messages to the API, returning the model's text responses.

**Attributes**:
*   `model`: An instance of `genai.GenerativeModel` representing the Gemini model being used (`gemini-2.5-flash`).
*   `chat_session`: Stores the active chat session object. It is initialized lazily when the first message is sent.

**Methods**:

*   **`__init__(self, api_key: str)`**
    *   **Description**: Initializes the `GeminiService` with the provided API key. Configures the `google-generativeai` library and sets up the `gemini-2.5-flash` model.
    *   **Parameters**:
        *   `api_key` (str): Your Google Gemini API key.
    *   **Return Value**: None.

*   **`send_message(self, user_message: str) -> str`**
    *   **Description**: Sends a user's message to the Gemini API. If no chat session is active, it starts a new one. It handles potential exceptions during the API call.
    *   **Parameters**:
        *   `user_message` (str): The message string provided by the user.
    *   **Returns**:
        *   `str`: The text response from the Gemini model, or a default message "No response received." if the response is empty, or an error message formatted as `"[Error]: {exception_message}"` if an exception occurs.
    *   **Example Usage**:
        ```python
        service = GeminiService("YOUR_API_KEY")
        response_text = service.send_message("What is the capital of France?")
        print(response_text)
        ```

---

#### Function: `main()`

**Description**:
The main entry point of the Gemini Chatbot application. This function is responsible for:
1.  Loading environment variables (specifically the API key).
2.  Validating that the API key is present and valid.
3.  Instantiating the `GeminiService`.
4.  Starting the interactive command-line chat loop.
5.  Handling user input, sending messages via `GeminiService`, and displaying responses.
6.  Exiting gracefully when the user types 'exit' or provides empty input.

**Parameters**: None.

**Return Value**: None.

**Example Usage**:
This function is called automatically when the script is run directly (`if __name__ == "__main__":`).

---

## .NET to Python Migration Notes

This project was converted from a .NET (C#) application to Python. The following outlines the key changes and considerations:

### Key Architectural Differences
*   **Language & Ecosystem**: Switched from C#/.NET ecosystem to Python. This impacts syntax, standard libraries, and package management.
*   **Async/Await**: .NET's `async`/`await` pattern for asynchronous operations was translated to Python's `async`/`await` (though in this specific conversion, the `google-generativeai` library's `send_message` is synchronous within the Python `GeminiService` method, simplifying the direct translation of the core chat logic).
*   **Dynamic Typing**: .NET's `dynamic` keyword used for the chat session (`dynamic session = _chatSession!;`) was replaced with standard Python object handling.

### Libraries Replaced
*   **`Mscc.GenerativeAI` (NuGet)** replaced by **`google-generativeai` (pip)**: This is the primary library for interacting with Google's Generative AI models. The Python library offers a similar, albeit syntactically different, interface for model initialization, chat session management, and message sending.
*   **`dotenv.net` (NuGet)** replaced by **`python-dotenv` (pip)**: Both libraries serve the same purpose of loading environment variables from a `.env` file, facilitating secure API key management.

### Behavioral Differences
*   **Error Handling**: The original .NET code used a `try-catch` block. The Python conversion uses a `try-except` block, which is the standard in Python for handling exceptions.
*   **Null Handling**: .NET's nullable reference types (`object?`) and null-conditional operator (`!`) were translated into Python's standard object handling and `if self.chat_session is None:` checks. Python's `or` operator for default values (`response.text or "No response received."`) is a concise way to handle potentially empty string responses.
*   **String Interpolation**: .NET's `$"\n[Error]: {ex.Message}"` was converted to Python's f-strings: `f"[Error]: {e}"`.

### Breaking Changes
There are no significant behavioral breaking changes introduced by this conversion. The Python application is designed to replicate the functionality of the original .NET application. The main difference users will notice is the change in syntax and the use of Python's standard libraries and idioms.

## License
[This project is not under any specific license. Please refer to the original .NET project for licensing details if applicable.]
