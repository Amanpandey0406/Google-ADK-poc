"""
Tools for the .NET to Python converter pipeline.
"""

import os
import subprocess
import shutil
import re
import zipfile


def clone_repo(repo_url: str) -> dict:
    print(f"DEBUG: Entering clone_repo with url: {repo_url}")
    try:
        repo_url_clean = repo_url.rstrip("/")
        if repo_url_clean.endswith(".git"):
            repo_name = repo_url_clean[:-4].split("/")[-1]
        else:
            repo_name = repo_url_clean.split("/")[-1]

        clone_dir = os.path.join(os.getcwd(), f"git_clone_{repo_name}")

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


def read_from_zip(zip_path: str) -> dict:
    """Extracts and reads all relevant .NET source files from a ZIP archive.

    Args:
        zip_path: Path to the ZIP file.

    Returns:
        dict: status, source_code, repo_name, and extract_dir.
    """
    print(f"DEBUG: Entering read_from_zip with path: {zip_path}")
    try:
        if not os.path.exists(zip_path):
            return {"status": "error", "error": f"ZIP file not found: {zip_path}"}

        if not zipfile.is_zipfile(zip_path):
            return {"status": "error", "error": f"Not a valid ZIP file: {zip_path}"}

        # Derive repo name from ZIP filename
        zip_basename = os.path.basename(zip_path)
        repo_name = os.path.splitext(zip_basename)[0]

        extract_dir = os.path.join(os.getcwd(), f"git_clone_{repo_name}")

        # Clean up if exists
        if os.path.exists(extract_dir):
            print(f"DEBUG: Removing existing directory: {extract_dir}")
            shutil.rmtree(extract_dir)

        os.makedirs(extract_dir, exist_ok=True)

        print(f"   📦 Extracting {zip_path} to {extract_dir}...")
        with zipfile.ZipFile(zip_path, "r") as zf:
            zf.extractall(extract_dir)

        # Read all relevant source files
        extensions = {".cs", ".csproj", ".sln", ".json", ".config", ".xml"}
        combined_code = ""
        file_count = 0
        all_files = []

        for root, dirs, files in os.walk(extract_dir):
            dirs[:] = [d for d in dirs if d not in [".git", "bin", "obj", "__MACOSX"]]
            for f in files:
                filepath = os.path.join(root, f)
                rel_path = os.path.relpath(filepath, extract_dir)
                all_files.append(rel_path)

                ext = os.path.splitext(f)[1].lower()
                if ext in extensions:
                    try:
                        with open(filepath, "r", encoding="utf-8", errors="ignore") as fh:
                            content = fh.read()
                        combined_code += f"\n// ===== FILE: {rel_path} =====\n{content}\n"
                        file_count += 1
                    except Exception:
                        continue

        if file_count == 0:
            return {"status": "error", "error": "No .NET source files found in the ZIP."}

        print(f"   ✅ Extracted! Read {file_count} source files from {len(all_files)} total files.")
        return {
            "status": "success",
            "source_code": combined_code,
            "repo_name": repo_name,
            "extract_dir": extract_dir,
            "file_count": file_count,
            "all_files": all_files,
        }
    except Exception as e:
        print(f"DEBUG: Exception in read_from_zip: {str(e)}")
        return {"status": "error", "error": str(e)}


def read_all_source_files(clone_dir: str) -> dict:
    """Reads all relevant source files (.cs, .csproj, .json, .config) from a cloned repo."""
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

        chunks = re.split(r"(?:^|\n)[#/\s]*(?:FILE|file|File):\s*(\S+)\s*\n", files_content)

        if len(chunks) > 1:
            for i in range(1, len(chunks), 2):
                filename = chunks[i].strip()
                code = chunks[i + 1].strip()

                code = re.sub(r"^```python\s*\n", "", code)
                code = re.sub(r"\n?```$", "", code)

                filepath = os.path.join(output_dir, filename)
                os.makedirs(os.path.dirname(filepath), exist_ok=True)

                with open(filepath, "w", encoding="utf-8") as f:
                    f.write(code + "\n")
                saved_files.append(filename)
                print(f"   💾 Saved: {filename}")
        else:
            print("   ⚠️ No # FILE markers found. Trying regex markdown fallback...")
            pattern = r"```python\s*\n(?:[#/\s]*(?:FILE:|file:)\s*(\S+)\s*\n)?(.*?)```"
            blocks = re.findall(pattern, files_content, re.DOTALL | re.IGNORECASE)

            for filename, code in blocks:
                if not filename:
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


def save_documentation(repo_name: str, doc_content: str) -> dict:
    """Saves generated documentation (README.md) to the output directory."""
    print(f"DEBUG: Entering save_documentation for repo: {repo_name}")
    try:
        output_dir = os.path.join(os.getcwd(), f"pycode_converted_{repo_name}")
        os.makedirs(output_dir, exist_ok=True)

        doc_content = re.sub(r"^#\s*FILE:\s*README\.md\s*\n", "", doc_content.strip())
        doc_content = re.sub(r"^```markdown\s*\n", "", doc_content)
        doc_content = re.sub(r"\n?```$", "", doc_content)

        filepath = os.path.join(output_dir, "README.md")
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(doc_content + "\n")

        print(f"   📝 Saved: README.md")
        return {
            "status": "success",
            "output_dir": output_dir,
            "saved_files": ["README.md"]
        }
    except Exception as e:
        print(f"DEBUG: Exception in save_documentation: {str(e)}")
        return {"status": "error", "error": str(e)}