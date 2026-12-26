# LangChain Multi-Agent Research System

An open-source AI research assistant built with LangChain and Streamlit. Enter a topic, and the system coordinates four specialized agents to search the web, inspect a reliable source, draft a structured report, and critique the result.

## Features

- **Web search** - Finds recent and relevant results with DuckDuckGo.
- **Source reading** - Scrapes readable content from a selected URL.
- **Research writing** - Produces a detailed report with findings and source links.
- **Critical review** - Scores the report and suggests clear improvements.
- **Streamlit interface** - Shows live pipeline progress and separates report, critique, search results, and scraped content into tabs.
- **Two run modes** - Use the interactive web UI or the command-line pipeline.

## Technologies used

- [Python](https://www.python.org/) - Core application language
- [LangChain](https://python.langchain.com/) - Agent and prompt orchestration
- [LangChain OpenRouter](https://pypi.org/project/langchain-openrouter/) - OpenRouter chat model integration
- [OpenRouter](https://openrouter.ai/) - Access to the configured LLM
- [Streamlit](https://streamlit.io/) - Interactive web interface
- [DuckDuckGo Search](https://pypi.org/project/ddgs/) - Web search through `DDGS`
- [BeautifulSoup](https://www.crummy.com/software/BeautifulSoup/bs4/doc/) - HTML parsing
- [Trafilatura](https://trafilatura.readthedocs.io/) and [Readability LXML](https://github.com/buriy/python-readability) - Readable web-content extraction
- [Requests](https://requests.readthedocs.io/) - HTTP requests
- [python-dotenv](https://pypi.org/project/python-dotenv/) - Environment variable loading
- [Rich](https://rich.readthedocs.io/) - Console logging

## Architecture

The application uses a sequential four-stage research pipeline:

```text
Topic
  |
  v
Search Agent ----> Web search tool (DuckDuckGo)
  |
  v
Reader Agent ----> Web scraping tool (Requests + BeautifulSoup)
  |
  v
Writer Chain ----> Structured Markdown research report
  |
  v
Critic Chain ----> Score, strengths, improvements, and verdict
```

The two LangChain agents use tools to collect external information, while the writer and critic are LLM prompt chains. Both the Streamlit UI and `main.py` call the shared implementation in `src/`.

```text
app.py                         Streamlit entry point
main.py                        Command-line example
src/
  agents/agents.py             LLM model, agents, writer and critic chains
  tools/tools.py               DuckDuckGo search and URL scraping tools
  pipeline/pipline.py          Sequential research pipeline
requirements.txt               Python dependencies
LICENSE                        Apache License 2.0
```

## Prerequisites

- Python 3.11 or newer
- [Anaconda](https://www.anaconda.com/) or Python's built-in `venv`
- An [OpenRouter API key](https://openrouter.ai/keys)

## Installation

### Option 1: Conda

```bash
git clone https://github.com/NOXUR10/LangChain-Multi-Agent-Research-System.git
cd LangChain-Multi-Agent-Research-System

conda create -n langagent python=3.12 -y
conda activate langagent-modern

python -m pip install --upgrade pip
pip install -r requirements.txt
```

### Option 2: Python virtual environment

```bash
git clone https://github.com/NOXUR10/LangChain-Multi-Agent-Research-System.git
cd LangChain-Multi-Agent-Research-System

python -m venv .venv
```

Activate the environment:

**Windows**

```powershell
.venv\Scripts\Activate.ps1
```

**Linux/macOS**

```bash
source .venv/bin/activate
```

Install the dependencies:

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

## Configuration

Create a `.env` file in the project root:

```dotenv
OPENROUTER_API_KEY=your_openrouter_api_key
```

The application loads this variable automatically with `python-dotenv`. Keep `.env` private and never commit API keys. The key is configured in `src/agents/agents.py`, and the model is currently set to `openrouter/free`.

## Usage

### Run the Streamlit application

```bash
streamlit run app.py
```

Open the local URL printed by Streamlit, enter a research topic, and start the pipeline. The report can be downloaded as a Markdown file.

### Run the command-line pipeline

Update the topic in `main.py`, then run:

```bash
python main.py
```

The pipeline prints the search results, scraped content, final report, and critic feedback to the terminal.

## Project workflow

1. The **Search Agent** calls `web_search` and gathers up to five DuckDuckGo results.
2. The **Reader Agent** receives those results, chooses a relevant URL, and calls `scrape_url`.
3. The **Writer Chain** combines the search and scraped content into a structured report.
4. The **Critic Chain** evaluates the report and returns a score, strengths, areas to improve, and a verdict.

## Contributing

Contributions are welcome.

1. Fork the repository.
2. Create a feature branch:
   ```bash
   git checkout -b feature/your-feature
   ```
3. Make and test your changes.
4. Commit with a clear message.
5. Open a pull request describing the change.

Please do not include API keys or generated research data containing secrets in commits.

## License

This project is licensed under the [Apache License 2.0](LICENSE).
