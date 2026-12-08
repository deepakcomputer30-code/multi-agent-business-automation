import subprocess, sys

print("Python version:", sys.version.split()[0], "\n")

packages = ["crewai", "langgraph", "langchain-openai", "langchain-core", "openai",
            "fastapi", "uvicorn", "python-dotenv", "pandas", "pydantic",
            "duckduckgo-search", "requests", "pytest"]

failed = []
for p in packages:
    print(f"Installing {p} ...", flush=True)
    r = subprocess.run([sys.executable, "-m", "pip", "install", p],
                       capture_output=True, text=True)
    if r.returncode == 0:
        print("  OK")
    else:
        print("  FAILED")
        print("  " + "\n  ".join(r.stderr.strip().splitlines()[-6:]))
        failed.append(p)

print("\n==== SUMMARY ====")
print("Failed packages:", failed if failed else "none")