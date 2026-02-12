import requests
import zipfile
import io
import os
import shutil

import time

def load_github_repo(repo_url):
    if not repo_url.startswith("https://github.com/"):
        raise ValueError("Invalid GitHub URL. Must start with https://github.com/")

    # Extract owner and repo
    parts = repo_url.rstrip("/").split("/")
    if len(parts) < 5:
        raise ValueError("Invalid GitHub repository URL. Expected format: https://github.com/owner/repo")
    
    owner = parts[3]
    repo = parts[4]
    clean_url = f"https://github.com/{owner}/{repo}"

    print(f"Downloading GitHub repository: {clean_url}...")

    # Try 'main' then 'master'
    branches = ["main", "master"]
    response = None
    
    for branch in branches:
        zip_url = f"{clean_url}/archive/refs/heads/{branch}.zip"
        try:
            res = requests.get(zip_url, timeout=15)
            if res.status_code == 200:
                response = res
                break
        except Exception as e:
            print(f"Failed to try branch {branch}: {e}")

    if not response:
        raise Exception(f"Could not find repository at {clean_url} with branch 'main' or 'master'. Status: {response.status_code if response else 'No response'}")

    # Clean up old data - More robust for Windows
    extract_path = os.path.join("data", "github_repo")
    if os.path.exists(extract_path):
        try:
            shutil.rmtree(extract_path)
        except Exception as e:
            print(f"Initial cleanup failed, retrying: {e}")
            time.sleep(1)
            shutil.rmtree(extract_path, ignore_errors=True)
            
    os.makedirs(extract_path, exist_ok=True)

    try:
        with zipfile.ZipFile(io.BytesIO(response.content)) as z:
            z.extractall(extract_path)
    except Exception as e:
        raise Exception(f"Failed to extract ZIP: {e}")

    print("Repository downloaded and extracted")

    all_text = ""
    # Traverse and collect code files
    for root, _, files in os.walk(extract_path):
        for file in files:
            # Skip hidden files and common non-code files
            if file.startswith('.') or any(file.endswith(ext) for ext in ['.png', '.jpg', '.jpeg', '.gif', '.pdf', '.zip', '.exe']):
                continue
                
            if file.endswith((".py", ".md", ".txt", ".java", ".js", ".html", ".css", ".cpp", ".c", ".h")):
                try:
                    file_path = os.path.join(root, file)
                    with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
                        content = f.read()
                        if content.strip():
                            all_text += f"\n\n--- FILE: {file} ---\n" + content
                except Exception as e:
                    print(f"Error reading {file}: {e}")

    return all_text
