"""
.NET to Python Multi-Agent Converter
Uses Google ADK SequentialAgent pipeline.
  1. RepoFetcherAgent     — clones repo OR reads ZIP file
  2. AnalyzerAgent        — analyzes code structure and creates a plan
  3. ConverterAgent       — converts C# to Python with requirements.txt
  4. DocumentationAgent   — generates README.md documentation
  5. ValidatorAgent       — saves all files and documentation
"""

from google.adk.agents.llm_agent import LlmAgent
from google.adk.agents.sequential_agent import SequentialAgent
from .tools import (
    clone_repo,
    read_all_source_files,
    read_from_zip,
    save_python_files,
    save_documentation,
)

MODEL = "gemini-1.5-flash"

# --- Stage 1: Clone Repo OR Read ZIP ---
repo_fetcher_agent = LlmAgent(
    name="RepoFetcherAgent",
    model=MODEL,
    instruction="""You are a Repository Fetcher agent.

Determine the input type from the user message:

CASE A — GitHub URL (starts with http):
1. Call `clone_repo(repo_url=...)` with the URL.
2. If success, call `read_all_source_files(clone_dir=...)` with the clone_dir from result.
3. Output the full source_code returned.

CASE B — ZIP file path (ends with .zip):
1. Call `read_from_zip(zip_path=...)` with the path provided.
2. Output the full source_code returned.

If any tool fails, report the error clearly.
Always output the complete source code at the end.""",
    description="Clones a GitHub repo OR extracts a ZIP file and reads all source files.",
    tools=[clone_repo, read_all_source_files, read_from_zip],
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
3. **Dependencies**: NuGet vs Python equivalents.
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

# --- Stage 4: Generate Documentation ---
documentation_agent = LlmAgent(
    name="DocumentationAgent",
    model=MODEL,
    instruction="""You are a Code Documentation Expert.

Using the original .NET source code and the converted Python code, generate comprehensive documentation.

**Original .NET Source:**
{dotnet_source_code}

**Converted Python Code:**
{python_code}

**Analysis Report:**
{analysis_report}

Generate a complete README.md with:

# <Project Name>

## Overview
- What the project does
- Key features

## Architecture
- System structure and agent/module breakdown

## Prerequisites
- Python version
- Required API keys

## Installation
- Step-by-step setup with virtual environment

## Usage
- How to run (both GitHub URL and ZIP modes)
- Example commands

## Configuration
- All .env variables explained

## Module Documentation
For EACH Python file:
- Purpose
- All classes and functions with parameters, return values, examples

## .NET to Python Migration Notes
- Architectural differences
- NuGet → pip replacements
- Behavioral differences

## License

Start your output with exactly: # FILE: README.md""",
    description="Generates comprehensive README.md documentation.",
    output_key="documentation",
)

# --- Stage 5: Save Files & Documentation ---
validator_agent = LlmAgent(
    name="ValidatorAgent",
    model=MODEL,
    instruction="""You are a Code Saving agent.

You MUST make TWO tool calls:

1. Call `save_python_files(repo_name=..., files_content=...)`:
   - repo_name: Extract from context (e.g. "dotnetgemini" or "SAG")
   - files_content: The full python_code: {python_code}

2. Call `save_documentation(repo_name=..., doc_content=...)`:
   - repo_name: Same repo name as above
   - doc_content: The full documentation: {documentation}

Report all files saved from both calls.""",
    description="Saves all converted Python files and README documentation to disk.",
    tools=[save_python_files, save_documentation],
    output_key="validation_result",
)

# --- Root Agent ---
root_agent = SequentialAgent(
    name="DotNetToPythonConverter",
    sub_agents=[
        repo_fetcher_agent,
        analyzer_agent,
        converter_agent,
        documentation_agent,
        validator_agent,
    ],
    description="Converts .NET codebases to Python — supports GitHub URLs and ZIP files.",
)