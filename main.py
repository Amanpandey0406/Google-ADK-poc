"""
.NET to Python Multi-Agent Converter — CLI

Usage:
    python main.py <github_repo_url>

Example:
    python main.py https://github.com/satyamk9git/dotnetgemini.git
"""

import sys
import asyncio
import os
from dotenv import load_dotenv

from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.genai import types

from dotnet_converter.agent import root_agent

load_dotenv()

APP_NAME = "dotnet_to_python_converter"
USER_ID = "cli_user"


async def run_conversion(repo_url: str):
    """Run the multi-agent conversion pipeline."""

    # Extract repo name robustly
    repo_url_clean = repo_url.rstrip("/")
    if repo_url_clean.endswith(".git"):
        repo_name = repo_url_clean[:-4].split("/")[-1]
    else:
        repo_name = repo_url_clean.split("/")[-1]

    print("=" * 60)
    print("  🔄 .NET → Python Multi-Agent Converter")
    print("  Powered by Google ADK")
    print("=" * 60)
    print(f"\n  📦 Repository : {repo_url}")
    print(f"  📂 Clone to   : git_clone_{repo_name}/")
    print(f"  📂 Output to  : pycode_converted_{repo_name}/")
    print()

    # Initialize
    session_service = InMemorySessionService()
    runner = Runner(
        agent=root_agent,
        app_name=APP_NAME,
        session_service=session_service,
    )
    session = await session_service.create_session(
        app_name=APP_NAME,
        user_id=USER_ID,
    )

    # Create the user message
    user_message = types.Content(
        role="user",
        parts=[types.Part.from_text(
            text=f"Convert this .NET repository to Python: {repo_url}"
        )],
    )

    # Run the pipeline
    final_response = ""
    current_agent = ""
    step_num = 0
    step_names = {
        "RepoFetcherAgent": "Step 1: Cloning & Reading Repository",
        "AnalyzerAgent": "Step 2: Analyzing Codebase",
        "ConverterAgent": "Step 3: Converting to Python",
        "ValidatorAgent": "Step 4: Saving Converted Files",
    }

    async for event in runner.run_async(
        user_id=USER_ID,
        session_id=session.id,
        new_message=user_message,
    ):
        if hasattr(event, 'author') and event.author and event.author != current_agent:
            current_agent = event.author
            if current_agent in step_names:
                step_num += 1
                print(f"\n{'─' * 50}")
                print(f"  🤖 {step_names[current_agent]}")
                print(f"{'─' * 50}")

        if event.is_final_response():
            if event.content and event.content.parts:
                for part in event.content.parts:
                    if part.text:
                        final_response += part.text

    print(f"\n{'=' * 60}")
    print(f"  ✅ CONVERSION COMPLETE!")
    print(f"{'=' * 60}")

    if final_response:
        # Show a trimmed summary
        lines = final_response.strip().split("\n")
        if len(lines) > 20:
            print(f"\n📋 Summary (showing last 20 lines):")
            print("\n".join(lines[-20:]))
        else:
            print(f"\n📋 Result:\n{final_response}")

    output_dir = os.path.join(os.getcwd(), f"pycode_converted_{repo_name}")
    if os.path.exists(output_dir):
        files = os.listdir(output_dir)
        print(f"\n📁 Output directory: pycode_converted_{repo_name}/")
        for f in files:
            size = os.path.getsize(os.path.join(output_dir, f))
            print(f"   📄 {f} ({size} bytes)")
    else:
        print(f"\n⚠️  Output directory not found. Check agent logs above.")

    print(f"\n{'=' * 60}")


def main():
    if len(sys.argv) < 2:
        print("Usage: python main.py <github_repo_url>")
        print()
        print("Example:")
        print("  python main.py https://github.com/satyamk9git/dotnetgemini.git")
        sys.exit(1)

    repo_url = sys.argv[1]

    if not repo_url.startswith("http"):
        print(f"❌ Error: '{repo_url}' doesn't look like a valid URL.")
        print("   Expected: https://github.com/username/repo.git")
        sys.exit(1)

    # Check API key
    load_dotenv()
    if not os.getenv("GOOGLE_API_KEY") or os.getenv("GOOGLE_API_KEY") == "YOUR_API_KEY_HERE":
        print("❌ Error: Set your GOOGLE_API_KEY in the .env file first!")
        sys.exit(1)

    asyncio.run(run_conversion(repo_url))


if __name__ == "__main__":
    main()
