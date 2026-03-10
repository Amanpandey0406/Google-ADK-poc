"""
.NET to Python Multi-Agent Converter
Uses Google ADK SequentialAgent pipeline.
  1. RepoFetcherAgent  — clones repo, reads all source files
  2. AnalyzerAgent     — analyzes code structure and creates a plan
  3. ConverterAgent    — converts C# to Python with requirements.txt
  4. ValidatorAgent    — saves all files
"""

from google.adk.agents.llm_agent import LlmAgent
from google.adk.agents.sequential_agent import SequentialAgent
from .tools import clone_repo, read_all_source_files, save_python_files

# --- Model ---
MODEL = "gemini-2.5-flash-lite"

# --- Stage 1: Clone & Read Repository ---
repo_fetcher_agent = LlmAgent(
    name="RepoFetcherAgent",
    model=MODEL,
    instruction="""You are a Repository Fetcher agent.

MANDATORY ACTION:
1. You MUST call `clone_repo(repo_url=...)` with the URL provided by the user.
2. If `clone_repo` returns success, you MUST then call `read_all_source_files(clone_dir=...)` using the `clone_dir` from the result.

Output the full source code returned by read_all_source_files.
If any tool fails, report the error clearly.""",
    description="Clones a GitHub repo and reads all source files.",
    tools=[clone_repo, read_all_source_files],
    output_key="dotnet_source_code",
)

# --- Stage 2: Analyze & Plan ---
analyzer_agent = LlmAgent(
    name="AnalyzerAgent",
    model=MODEL,
    instruction="""You are a .NET Code Analyzer and Conversion Planner.

Analyze this C# source code thoroughly:
{dotnet_source_code}

Produce a structured conversion plan:
1. **Overview**: Purpose and core logic.
2. **Logic**: How API calls and data flow work.
3. **Dependencies**: NuGet vs Python.
4. **Files**: List which Python files to create.
5. **requirements.txt**: Packages to include.""",
    description="Analyzes C# code and creates a conversion plan.",
    output_key="analysis_report",
)

# --- Stage 3: Convert to Python ---
converter_agent = LlmAgent(
    name="ConverterAgent",
    model=MODEL,
    instruction="""You are a .NET to Python Code Converter.

**Plan:**
{analysis_report}

**C# Source:**
{dotnet_source_code}

TASK: Convert the entire app to Python. 
RULES:
1. Output MULTIPLE files.
2. Every file MUST be preceded by: `# FILE: filename.ext`
3. Include a `requirements.txt` file.
4. Use `google-generativeai` and `python-dotenv`.

Format:
# FILE: requirements.txt
...
# FILE: main.py
...""",
    description="Converts C# code to Python.",
    output_key="python_code",
)

# --- Stage 4: Save ---
validator_agent = LlmAgent(
    name="ValidatorAgent",
    model=MODEL,
    instruction="""You are a Code Saving agent.

Call `save_python_files(repo_name=..., files_content=...)` using:
- repo_name: Extract from context (e.g. dotnetgemini)
- files_content: The python_code from previous agent.

Report which files were saved.""",
    description="Saves converted files to disk.",
    tools=[save_python_files],
    output_key="validation_result",
)

# --- Root Agent ---
root_agent = SequentialAgent(
    name="DotNetToPythonConverter",
    sub_agents=[
        repo_fetcher_agent,
        analyzer_agent,
        converter_agent,
        validator_agent,
    ],
    description="Streamlined conversion pipeline.",
)
