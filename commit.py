#!/usr/bin/env python3
"""Git Commit Helper - AI-powered commit message generator using local Ollama."""

import subprocess
import json
import sys
import re

def run_cmd(cmd):
    result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
    return result.stdout.strip(), result.stderr.strip()

def get_staged_diff():
    """Get the diff of staged changes."""
    stdout, _ = run_cmd("git diff --cached --no-color")
    if not stdout:
        return None
    return stdout

def get_ollama_response(prompt, model="qwen3:latest"):
    """Send prompt to local Ollama and get response."""
    payload = {
        "model": model,
        "prompt": prompt,
        "stream": False
    }
    
    cmd = f'echo \'{json.dumps(payload)}\' | curl -s -X POST http://localhost:11434/api/generate -d @-'
    stdout, stderr = run_cmd(cmd)
    
    try:
        response = json.loads(stdout)
        return response.get("response", "").strip()
    except:
        return None

def generate_commit_message(diff):
    """Generate commit message using AI."""
    prompt = f"""You are a git commit message generator. Analyze the following code diff and generate a concise, descriptive commit message in Conventional Commits format:

Format: <type>(<scope>): <description>

Types: feat, fix, docs, style, refactor, test, chore, perf, ci, build

Rules:
- Use imperative mood
- Keep subject line under 50 characters
- Don't end with period
- If multiple files, pick the most important change
- Be specific but concise

Code diff:
{diff[:3000]}

Respond with ONLY the commit message, nothing else."""

    message = get_ollama_response(prompt)
    return message if message else None

def main():
    print("🔍 Checking git status...")
    
    diff = get_staged_diff()
    if not diff:
        print("❌ No staged changes found. Run 'git add <files>' first.")
        sys.exit(1)
    
    files = run_cmd("git diff --cached --name-only")[0].split('\n')
    print(f"📝 Staged files: {len(files)}")
    for f in files[:5]:
        print(f"   - {f}")
    if len(files) > 5:
        print(f"   ... and {len(files) - 5} more")
    
    print("\n🤖 Generating commit message with AI...")
    message = generate_commit_message(diff)
    
    if not message:
        print("❌ Failed to get response from Ollama. Is it running?")
        sys.exit(1)
    
    # Clean up the message
    message = message.strip()
    # Remove quotes if present
    message = re.sub(r'^["\']|["\']$', '', message)
    
    print(f"\n✅ Generated commit message:")
    print(f"\n   {message}\n")
    
    confirm = input("Use this message? [Y/n]: ").strip().lower()
    if confirm == 'y' or not confirm:
        run_cmd(f'git commit -m "{message}"')
        print("✅ Commit created!")
    else:
        print("❌ Commit cancelled.")

if __name__ == "__main__":
    main()
