from pathlib import Path

folders = [
    "app/ingest", "app/index", "app/agent", "app/api", "app/notify",
    "tests", "eval", "data/raw", ".github/workflows",
]
for f in folders:
    Path(f).mkdir(parents=True, exist_ok=True)
    if f.startswith("app"):
        (Path(f) / "__init__.py").touch()
Path("app/__init__.py").touch()

Path(".gitignore").write_text(".venv/\n.env\n__pycache__/\ndata/raw/\n*.pyc\n")
Path(".env.example").write_text("GEMINI_API_KEY=\nPINECONE_API_KEY=\nSMTP_USER=\nSMTP_APP_PASSWORD=\n")
Path("requirements.txt").write_text("requests\nbeautifulsoup4\npypdf\npython-dotenv\n")
print("Done")