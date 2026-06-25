import os
import sys
import streamlit.web.cli as stcli

def resolve_path(path):
    """
    Ensures the exe can find app.py whether it's running as a script
    or running out of PyInstaller's temporary _MEIPASS directory.
    """
    if getattr(sys, 'frozen', False):
        # If running as an exe
        cwd = sys._MEIPASS
    else:
        # If running as a script
        cwd = os.getcwd()
    return os.path.abspath(os.path.join(cwd, path))

if __name__ == "__main__":
    app_path = resolve_path("app.py")
    
    # Simulate the command: streamlit run app.py
    sys.argv = [
        "streamlit",
        "run",
        app_path,
        "--global.developmentMode=false",
    ]
    sys.exit(stcli.main())