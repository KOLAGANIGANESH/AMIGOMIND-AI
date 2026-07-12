import subprocess
import sys
import platform

def get_python_version():
    return platform.python_version()

def get_pip_version():
    try:
        res = subprocess.run([sys.executable, "-m", "pip", "--version"], capture_output=True, text=True)
        return res.stdout.split()[1]
    except Exception:
        return "Unknown"

def main():
    print("Upgrading pip...")
    subprocess.run([sys.executable, "-m", "pip", "install", "--upgrade", "pip"], capture_output=True)

    with open("requirements.txt", "r", encoding="utf-8") as f:
        lines = f.readlines()

    packages = []
    for line in lines:
        line = line.strip()
        if line and not line.startswith("#"):
            packages.append(line.split()[0]) # Just get the package spec

    failed = []
    for pkg in packages:
        print(f"Installing {pkg}...")
        res = subprocess.run([sys.executable, "-m", "pip", "install", pkg], capture_output=True, text=True)
        if res.returncode != 0:
            print(f"Failed to install {pkg}")
            failed.append(pkg)
            
    print("\n--- Installation Summary ---")
    print(f"Python Version: {get_python_version()}")
    print(f"Pip Version: {get_pip_version()}")
    print("Failed packages:", failed)

if __name__ == "__main__":
    main()
