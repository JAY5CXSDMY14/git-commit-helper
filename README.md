# Git Commit Helper

AI-powered commit message generator using local Ollama model.

## Features
- Analyzes staged git changes
- Generates Conventional Commits format messages
- Uses local LLM (no API costs)

## Usage
```bash
# Stage your changes
git add .

# Generate commit message
python3 commit.py
```

## Requirements
- Python 3.8+
- Ollama with qwen3 model
