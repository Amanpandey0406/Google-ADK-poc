"""
Tools for the .NET to Python converter pipeline.
"""

import os
import glob
import subprocess
import shutil
import re


def clone_repo(repo_url: str) -> dict:
    print(f"DEBUG: Entering clone_repo with url: {repo_url}")
    try:
        # Extract repo name from URL robustly
        repo_url_clean = repo_url.rstrip("/")
        if repo_url_clean.endswith(".git"):
            repo_name = repo_url_clean[:-4].split("/")[-1]
        else:
            repo_name = repo_url_clean.split("/")[-1]
            
        clone_dir = os.path.join(os.getcwd(), f"git_clone_{repo_name}")

        # Clean up if exists
        if os.path.exists(clone_dir):
            print(f"DEBUG: Removing existing directory: {clone_dir}")
            shutil.rmtree(clone_dir)

        print(f"   📥 Cloning into {clone_dir}...")
        result = subprocess.run(
            ["git", "clone", "--depth", "1", repo_url, clone_dir],
            capture_output=True, text=True, timeout=120
        )
        if result.returncode != 0:
            print(f"DEBUG: Git clone failed: {result.stderr}")
            return {"status": "error", "error": f"Git clone failed: {result.stderr}"}

        # List all source files
        all_files = []
        for root, dirs, files in os.walk(clone_dir):
            dirs[:] = [d for d in dirs if d not in [".git", "bin", "obj"]]
            for f in files:
                all_files.append(os.path.relpath(os.path.join(root, f), clone_dir))

        print(f"   ✅ Cloned! Found {len(all_files)} files.")
        return {
            "status": "success",
            "clone_dir": clone_dir,
            "repo_name": repo_name,
            "files": all_files,
        }
    except Exception as e:
        print(f"DEBUG: Exception in clone_repo: {str(e)}")
        return {"status": "error", "error": str(e)}


def read_all_source_files(clone_dir: str) -> dict:
    """Reads all relevant source files (.cs, .csproj, .json, .config) from a cloned repo.

    Args:
        clone_dir: Path to the cloned repository directory.

    Returns:
        dict: status and combined source code string.
    """
    try:
        extensions = {".cs", ".csproj", ".sln", ".json", ".config", ".xml"}
        combined_code = ""
        file_count = 0

        for root, dirs, files in os.walk(clone_dir):
            dirs[:] = [d for d in dirs if d not in [".git", "bin", "obj"]]
            for f in files:
                ext = os.path.splitext(f)[1].lower()
                if ext in extensions:
                    filepath = os.path.join(root, f)
                    rel_path = os.path.relpath(filepath, clone_dir)
                    try:
                        with open(filepath, "r", encoding="utf-8", errors="ignore") as fh:
                            content = fh.read()
                        combined_code += f"\n// ===== FILE: {rel_path} =====\n{content}\n"
                        file_count += 1
                    except Exception:
                        continue

        if file_count == 0:
            return {"status": "error", "error": "No source files found in the repository."}

        print(f"   📄 Read {file_count} source files.")
        return {"status": "success", "source_code": combined_code, "file_count": file_count}
    except Exception as e:
        return {"status": "error", "error": str(e)}


def save_python_files(repo_name: str, files_content: str) -> dict:
    print(f"DEBUG: Entering save_python_files for repo: {repo_name}")
    try:
        output_dir = os.path.join(os.getcwd(), f"pycode_converted_{repo_name}")
        os.makedirs(output_dir, exist_ok=True)

        saved_files = []

        # Robust splitting by # FILE: filename marker
        # We look for lines that look like a file marker
        chunks = re.split(r"(?:^|\n)[#/\s]*(?:FILE|file|File):\s*(\S+)\s*\n", files_content)
        
        # re.split with a capturing group returns [prefix, name1, content1, name2, content2, ...]
        if len(chunks) > 1:
            # First element is the prefix (usually empty or intro text), skip it
            for i in range(1, len(chunks), 2):
                filename = chunks[i].strip()
                code = chunks[i+1].strip()
                
                # Cleanup code (strip markdown fences if model included them inside the marker section)
                code = re.sub(r"^```python\s*\n", "", code)
                code = re.sub(r"\n?```$", "", code)
                
                filepath = os.path.join(output_dir, filename)
                os.makedirs(os.path.dirname(filepath), exist_ok=True)
                
                with open(filepath, "w", encoding="utf-8") as f:
                    f.write(code + "\n")
                saved_files.append(filename)
                print(f"   💾 Saved: {filename}")
        else:
            # Fallback 1: Split by markdown blocks if no # FILE markers were outside the blocks
            print("   ⚠️ No # FILE markers found. Trying regex markdown fallback...")
            pattern = r"```python\s*\n(?:[#/\s]*(?:FILE:|file:)\s*(\S+)\s*\n)?(.*?)```"
            blocks = re.findall(pattern, files_content, re.DOTALL | re.IGNORECASE)
            
            for filename, code in blocks:
                if not filename:
                    # Guess filename
                    if "import pytest" in code or "def test_" in code:
                        filename = f"test_module_{len(saved_files)}.py"
                    elif "requirements" in code.lower() or "==" in code.split("\n")[0]:
                        filename = "requirements.txt"
                    else:
                        filename = f"module_{len(saved_files)}.py"
                
                filepath = os.path.join(output_dir, filename)
                os.makedirs(os.path.dirname(filepath), exist_ok=True)
                with open(filepath, "w", encoding="utf-8") as f:
                    f.write(code.strip() + "\n")
                saved_files.append(filename)
                print(f"   💾 Saved: {filename} (markdown block)")

        if not saved_files:
            # Ultimate fallback: save all as main.py
            filepath = os.path.join(output_dir, "main.py")
            with open(filepath, "w", encoding="utf-8") as f:
                f.write(files_content.strip() + "\n")
            saved_files.append("main.py")
            print("   💾 Saved: main.py (ultimate fallback)")

        return {
            "status": "success",
            "output_dir": output_dir,
            "saved_files": saved_files
        }
    except Exception as e:
        print(f"DEBUG: Exception in save_python_files: {str(e)}")
        return {"status": "error", "error": str(e)}


