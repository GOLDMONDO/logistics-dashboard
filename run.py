# run.py (must be in root)

# Add the 'src' folder to your Python path so it can find the modules there.
import sys
from pathlib import Path
sys.path.append(str(Path(__file__).parent / "src"))

# Now import and run the application from src.dashboard
from src.dashboard import app

if __name__ == "__main__":
    # You can change debug=False for production
    app.run(debug=True, host='127.0.0.1', port=8050)