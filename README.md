# 🔬 AI Research Agent

An autonomous multi-agent research pipeline that searches the web, scrapes content, writes a structured report, and critiques it — all powered by **Groq LLaMA 3.3** and **LangChain**, with a clean **Streamlit UI**.

---

## 🚀 What It Does

Given any research topic, the pipeline runs 4 automated steps:

| Step | Agent / Chain | What It Does |
|------|--------------|--------------|
| 1 | 🔍 **Search Agent** | Queries the web via Tavily and returns titles, URLs, and snippets |
| 2 | 📖 **Reader Agent** | Picks the most relevant URL and scrapes its full content |
| 3 | ✍️ **Writer Chain** | Synthesises the research into a structured report |
| 4 | 🧐 **Critic Chain** | Reviews the report and gives a score, strengths, and improvements |

---

## 🛠️ Tech Stack

- **LLM** — [Groq](https://console.groq.com) · `llama-3.3-70b-versatile`
- **Orchestration** — [LangChain](https://www.langchain.com/)
- **Web Search** — [Tavily](https://tavily.com/)
- **Web Scraping** — `requests` + `BeautifulSoup4`
- **UI** — [Streamlit](https://streamlit.io/)

---

## 📁 Project Structure

```
├── app.py            # Streamlit UI
├── pipeline.py       # Orchestrates all 4 pipeline steps
├── agents.py         # Search agent, Reader agent, Writer & Critic chains
├── tools.py          # web_search and scrape_url LangChain tools
├── requirments.txt   # Python dependencies
└── .env              # API keys (never commit this)
```

---

## ⚙️ Setup

### 1. Clone the repo

```bash
git clone https://github.com/your-username/ai-research-agent.git
cd ai-research-agent
```

### 2. Install dependencies

```bash
pip install -r requirments.txt
```

### 3. Configure API keys

Create a `.env` file in the project root:

```env
GROQ_API_KEY=gsk_your_groq_api_key_here
TAVILY_API_KEY=tvly_your_tavily_api_key_here
```

Get your keys here:
- Groq → [console.groq.com](https://console.groq.com)
- Tavily → [tavily.com](https://tavily.com)

Both offer free tiers.

### 4. Run the app

```bash
streamlit run app.py
```

Or run the pipeline directly from the terminal:

```bash
python pipeline.py
```

---

## 🖥️ UI Overview

The Streamlit interface provides:

- **Topic input** — enter any research topic
- **Live step status** — each pipeline stage updates in real time as it runs
- **3 result tabs:**
  - 📄 **Full Report** — the complete written report with a download button
  - 🧐 **Critic Review** — parsed score badge, strengths, areas to improve, and a one-line verdict
  - 🔎 **Raw Research** — the raw search results and scraped content for transparency

---

## 📄 Report Structure

Every generated report follows this format:

- **Introduction** — overview of the topic
- **Key Findings** — minimum 3 well-explained points
- **Conclusion** — summary and takeaways
- **Sources** — all URLs found during research

---

## 🧐 Critic Output Format

```
Score: X/10

Strengths:
- ...

Areas to Improve:
- ...

One line verdict:
...
```

---

## 🔧 Customisation

**Swap the model** — edit `agents.py`:
```python
llm = ChatGroq(model="llama3-8b-8192", temperature=0)   # faster, lighter
llm = ChatGroq(model="mixtral-8x7b-32768", temperature=0) # large context
```

**Change search depth** — edit `tools.py`:
```python
results = tavily.search(query=query, max_results=10)  # default is 5
```

**Adjust report style** — edit the `writer_prompt` in `agents.py` to change tone, length, or structure.

---

## 📦 Dependencies

```
langchain>=0.2.0
langchain-core>=0.2.0
langchain-community>=0.2.0
langchain-groq>=0.1.0
groq>=0.9.0
tavily-python>=0.3.0
beautifulsoup4>=4.12.0
requests>=2.31.0
streamlit
python-dotenv>=1.0.0
rich>=13.7.0
pydantic>=2.5.0
```

---

## 📝 License

MIT — free to use, modify, and distribute.
