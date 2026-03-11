"""
.NET to Python Multi-Agent Converter — CLI

Usage:
    python main.py <github_repo_url>
    python main.py --zip <path_to_zip_file>

Examples:
    python main.py https://github.com/satyamk9git/dotnetgemini.git
    python main.py --zip SAG.zip
    python main.py --zip /path/to/MyApp.zip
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


async def run_conversion(input_source: str, is_zip: bool = False):
    """Run the multi-agent conversion pipeline."""

    # Derive repo name
    if is_zip:
        repo_name = os.path.splitext(os.path.basename(input_source))[0]
        display_source = f"ZIP: {input_source}"
        user_text = f"Convert this .NET ZIP file to Python: {input_source}"
    else:
        repo_url_clean = input_source.rstrip("/")
        repo_name = (
            repo_url_clean[:-4].split("/")[-1]
            if repo_url_clean.endswith(".git")
            else repo_url_clean.split("/")[-1]
        )
        display_source = f"GitHub: {input_source}"
        user_text = f"Convert this .NET repository to Python: {input_source}"

    print("=" * 60)
    print("  🔄 .NET → Python Multi-Agent Converter")
    print("  Powered by Google ADK")
    print("=" * 60)
    print(f"\n  📦 Source  : {display_source}")
    print(f"  📂 Output  : pycode_converted_{repo_name}/")
    print()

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

    user_message = types.Content(
        role="user",
        parts=[types.Part.from_text(text=user_text)],
    )

    final_response = ""
    current_agent = ""
    step_names = {
        "RepoFetcherAgent":   "Step 1: Reading Source Files",
        "AnalyzerAgent":      "Step 2: Analyzing Codebase",
        "ConverterAgent":     "Step 3: Converting to Python",
        "DocumentationAgent": "Step 4: Generating Documentation",
        "ValidatorAgent":     "Step 5: Saving All Files",
    }

    async for event in runner.run_async(
        user_id=USER_ID,
        session_id=session.id,
        new_message=user_message,
    ):
        if hasattr(event, 'author') and event.author and event.author != current_agent:
            current_agent = event.author
            if current_agent in step_names:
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
        for f in sorted(files):
            size = os.path.getsize(os.path.join(output_dir, f))
            icon = "📝" if f.endswith(".md") else "📄"
            print(f"   {icon} {f} ({size} bytes)")
    else:
        print(f"\n⚠️  Output directory not found. Check agent logs above.")

    print(f"\n{'=' * 60}")


def main():
    # Parse arguments
    if len(sys.argv) < 2:
        print("Usage:")
        print("  python main.py <github_repo_url>")
        print("  python main.py --zip <path_to_zip>")
        print()
        print("Examples:")
        print("  python main.py https://github.com/satyamk9git/dotnetgemini.git")
        print("  python main.py --zip SAG.zip")
        sys.exit(1)

    is_zip = False
    input_source = ""

    if sys.argv[1] == "--zip":
        if len(sys.argv) < 3:
            print("❌ Error: Please provide a ZIP file path after --zip")
            print("   Example: python main.py --zip SAG.zip")
            sys.exit(1)
        is_zip = True
        input_source = sys.argv[2]

        # Validate ZIP exists
        if not os.path.exists(input_source):
            print(f"❌ Error: ZIP file not found: '{input_source}'")
            print(f"   Make sure the file is in: {os.getcwd()}")
            sys.exit(1)

        if not input_source.lower().endswith(".zip"):
            print(f"⚠️  Warning: '{input_source}' doesn't end in .zip — proceeding anyway.")

    else:
        input_source = sys.argv[1]
        if not input_source.startswith("http"):
            print(f"❌ Error: '{input_source}' doesn't look like a valid URL.")
            print("   For URLs : python main.py https://github.com/user/repo.git")
            print("   For ZIPs : python main.py --zip myrepo.zip")
            sys.exit(1)

    # Check API key
    load_dotenv()
    if not os.getenv("GOOGLE_API_KEY") or os.getenv("GOOGLE_API_KEY") == "YOUR_API_KEY_HERE":
        print("❌ Error: Set your GOOGLE_API_KEY in the .env file first!")
        sys.exit(1)

    asyncio.run(run_conversion(input_source, is_zip=is_zip))


if __name__ == "__main__":
    main()