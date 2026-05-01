# AI Browser Agent
This agentic application leverage the reasoning capabilities of large language models (LLMs) and web scrapping tools to perform complex searching tasks accross a website. The agent is designed to navigate through a website, extract relevant information, and provide concise answers to user queries.

## Features

* **Content extraction**: detect and extract relevant elements from web pages in order to answer a user's query or perform a specific task.
* **Answer queries**: the agent can answer questions based on the extracted content, providing concise and accurate responses.
* **Summarization**: the agent can just summarize the content of a given webpages.
* **Navigation**: the agent can navigate through a website, following links and exploring different pages to gather information or search for the adecuate answer to a user's query.

![alt text](assets/demo.png)

## Project layout

```
ai-browser-agent/
├── pyproject.toml          # uv-managed project + dependencies
├── .env.example            # template for required environment variables
├── src/ai_browser_agent/
│   ├── config.py           # LLM + env configuration (Groq)
│   ├── state.py            # WebScrapingState (pydantic)
│   ├── content.py          # HTML/link/reachability helpers
│   ├── browser.py          # headless Selenium content fetcher
│   ├── tools.py            # LLM-powered tools (answer / summarize / link picker)
│   ├── utils.py            # Auxiliary nodes (URL extractor, error handlers)
│   ├── graph.py            # LangGraph wiring
│   ├── ui.py               # Gradio interface
│   └── __main__.py         # `python -m ai_browser_agent` entry point
```

## Requirements

* Python 3.11+
* [uv](https://docs.astral.sh/uv/) for dependency management
* Google Chrome / Chromium installed on the host (Selenium 4 auto-manages the driver)
* A Groq API key

## Setup

```bash
# 1. Install dependencies into a uv-managed virtualenv
uv sync

# 2. Configure secrets
cp .env.example .env
# then edit .env and set GROQ_API_KEY
```

## Usage

Launch the Gradio UI:

```bash
uv run ai-browser-agent
```

or equivalently:

```bash
uv run python -m ai_browser_agent
```

Gradio will print a local URL (and optionally a public share link). Open it, paste an initial URL, type your question or summarization instruction, and press **Start**.

### Configuration

Environment variables (read from `.env`):

| Variable          | Default                      | Description                                  |
|-------------------|------------------------------|----------------------------------------------|
| `GROQ_API_KEY`    | *(required)*                 | API key for Groq                             |
| `LLM_MODEL_NAME`  | `llama-3.3-70b-versatile`    | Any chat model supported by Groq             |
| `LLM_TEMPERATURE` | `0.5`                        | Sampling temperature                         |

## Implementation details

### Pipeline design
The agent follows a structured pipeline to process user queries and interact with websites effectively. The pipeline consists of the following stages:

![alt text](assets/design.png)

### Tech stack
* **Python 3.11+**: the primary programming language used for developing the agent.
* **uv**: project and dependency manager.
* **BeautifulSoup**: a Python library for web scraping, used to extract content from web pages.
* **Trafilatura**: extracts clean main content from raw HTML.
* **Selenium (headless Chrome)**: renders pages so JS-driven sites are reachable.
* **Groq + LangChain**: reasoning and tool-use over the extracted content.
* **LangGraph**: a framework for building and managing complex workflows, used to orchestrate the different components of the agent.
* **Gradio**: a Python library for creating interactive user interfaces, used to build the front-end of the application.
