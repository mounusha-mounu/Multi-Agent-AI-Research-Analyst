# Multi-Agent AI Research Analyst

A portfolio project that uses LangGraph to coordinate specialized AI agents:
Researcher, Analyst, Fact Checker, and Report Writer.

## Features
- Live web search using Tavily
- Multi-step agent workflow orchestrated with LangGraph
- Groq-powered LLM calls
- Source-linked research output
- Streamlit user interface
- Markdown report download and local saving

## Screenshot

![Multi-Agent AI Research Analyst application interface](assets/app-screenshot.png)

## Requirements
- Python 3.13.3 (recommended for this project)
- Groq API key
- Tavily API key (Tavily also documents limited keyless search access)

## 1. Extract and open the project
Extract the ZIP file. In VS Code, choose **File > Open Folder** and select
`multi_agent_research_analyst`.

## 2. Create a virtual environment (Windows PowerShell)
```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\Activate.ps1
```
If PowerShell blocks activation, use:
```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

## 3. Install dependencies
```powershell
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

## 4. Configure API keys
Copy `.env.example` to a new file named `.env`:
```powershell
Copy-Item .env.example .env
```
Open `.env` and replace the placeholders:
```env
GROQ_API_KEY=your_real_groq_key
TAVILY_API_KEY=your_real_tavily_key
GROQ_MODEL=openai/gpt-oss-120b
MAX_SEARCH_RESULTS=6
```
Use a model ID currently enabled in your Groq account. The default is configurable.

## 5. Run the app
```powershell
python -m streamlit run app.py
```
Streamlit prints a local URL, usually `http://localhost:8501`.

## 6. Test with a topic
Try:
- What are the latest applications of generative AI in healthcare?
- What are the benefits and risks of AI agents in enterprise workflows?
- How is renewable energy storage evolving?

## 7. GitHub
Create an empty GitHub repository, then run:
```powershell
git init
git add .
git commit -m "Build multi-agent AI research analyst"
git branch -M main
git remote add origin https://github.com/YOUR-USERNAME/multi-agent-research-analyst.git
git push -u origin main
```
The `.gitignore` excludes `.env`. Before pushing, verify that no secrets are staged:
```powershell
git status
```

## 8. Deployment
For Streamlit Community Cloud:
1. Push the project to GitHub.
2. Sign in at https://share.streamlit.io/.
3. Create an app and select the repository, branch `main`, and `app.py`.
4. In app settings, add `GROQ_API_KEY`, `TAVILY_API_KEY`, `GROQ_MODEL`, and `MAX_SEARCH_RESULTS` as secrets.
5. Deploy and test the public URL.

Do not commit `.env` or expose API keys in screenshots, logs, or GitHub.

## Architecture
`app.py` -> `research_graph.py` -> Researcher -> Analyst -> Fact Checker -> Report Writer

The current implementation is a sequential LangGraph workflow. The agents are specialized LLM calls coordinated by a graph; it is not a set of independent background services.

## Limitations and responsible use
- Search results are not guaranteed to be complete or authoritative.
- The fact-checking agent checks whether claims are supported by retrieved material; it does not prove that claims are true.
- Review citations and important claims before relying on or publishing a report.
- The app does not execute arbitrary code or take external actions.

## Troubleshooting
- `GROQ_API_KEY is missing`: check `.env` filename and key.
- Model not found: choose an active model ID from https://console.groq.com/docs/models and update `GROQ_MODEL`.
- Tavily errors: verify the API key, account limits, and network.
- Import errors: activate `.venv` and reinstall requirements.
