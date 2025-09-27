@echo off
echo Please set your OPENAI_API_KEY environment variable before running this script
echo Example: set OPENAI_API_KEY=your_api_key_here
echo.

echo Starting FastAPI server...
start "FastAPI Server" cmd /k "uv run python -m uvicorn main:app --host 0.0.0.0 --port 8000"

echo Starting Streamlit server...
start "Streamlit Server" cmd /k "uv run streamlit run streamlit_app.py --server.port 8501"

echo Both servers starting...
echo FastAPI: http://localhost:8000
echo Streamlit: http://localhost:8501
pause
