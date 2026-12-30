$ErrorActionPreference = "Stop"

$streamlit = Join-Path $env:LOCALAPPDATA "Python\pythoncore-3.14-64\Scripts\streamlit.exe"

if (-not (Test-Path $streamlit)) {
    Write-Error "Streamlit was not found at $streamlit. Run: pip install -r requirements.txt"
}

$env:STREAMLIT_BROWSER_GATHER_USAGE_STATS = "false"

& $streamlit run "$PSScriptRoot\app.py" --server.headless true
