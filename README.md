# 🤖 AI-Powered Slack Support Bot (RAG-based)

A Retrieval-Augmented Generation (RAG) chatbot integrated with Slack that automatically learns from historical support conversations and answers user queries in real time.

---

## 📌 Overview

This bot ingests threaded Slack conversations from a support channel, processes them using an LLM to extract structured query-resolution pairs, builds a FAISS vector knowledge base, and then serves intelligent answers to new user queries — all within Slack itself.

---

## 🏗️ Architecture & Flow

```
Slack Channel
     │
     ▼
1. Data Ingestion (main.py)
   └── Fetch threaded messages via Slack SDK
   └── Filter out bots, deleted, empty, low-quality messages
   └── Write raw data → raw_slack_extract.txt
     │
     ▼
2. Preprocessing (preprocess.py)
   └── Clean Slack markup (mentions, formatting)
   └── Assign roles: first message = User, rest = Support
   └── Output → clean_threads.txt
     │
     ▼
3. Further Filtering (further_preprocessing.py)
   └── Remove Slack system noise ("has joined the channel", etc.)
   └── Validate threads (must have both User + Support lines)
   └── Output → output.txt
     │
     ▼
4. LLM Processing (llm_processor.py + aihubconfig.py)
   └── Send each thread to Gemma 4 31B via AI Hub API
   └── Extract structured Query: / Solution: pairs
   └── Skip threads with no valid resolution
   └── Output → structured_output.txt
     │
     ▼
5. Knowledge Base (main.py)
   └── Load structured_output.txt
   └── Split into chunks (CharacterTextSplitter)
   └── Embed using FastEmbed
   └── Store in FAISS vector index
     │
     ▼
6. Slack Bot (main.py)
   └── Listen for @mentions via Socket Mode
   └── Run query through RetrievalQA chain
   └── Retrieve relevant chunks from FAISS
   └── Generate answer via CustomCloudLLM (Gemma 4 31B)
   └── Reply in thread on Slack
```

---

## 📁 File Structure

| File | Purpose |
|---|---|
| `main.py` | Entry point — orchestrates ingestion, KB creation, and Slack bot |
| `preprocess.py` | Cleans raw Slack messages, assigns User/Support roles |
| `further_preprocessing.py` | Removes noise, validates threads |
| `llm_processor.py` | Sends threads to LLM, extracts Query/Solution pairs |
| `aihubconfig.py` | API wrapper for the AI Hub (Gemma 4 31B) |
| `customLLMWrapper.py` | LangChain-compatible custom LLM wrapper for the AI Hub |

---

## ⚙️ Setup & Installation

### Prerequisites

- Python 3.9+
- A Slack App with:
  - `app_mentions:read`, `channels:history`, `chat:write` scopes
  - Socket Mode enabled
- Access to an AI Hub endpoint (OpenAI-compatible API)

### Install Dependencies

```bash
pip install slack-bolt slack-sdk langchain langchain-community faiss-cpu fastembed python-dotenv requests
```

### Environment Variables

Create a `.env` file:

```env
SLACK_BOT_TOKEN=xoxb-...
SLACK_APP_TOKEN=xapp-...
CHANNEL_ID=C0XXXXXXXXX
AI_HUB_URL=https://your-ai-hub-endpoint/v1/chat/completions
AI_HUB_TOKEN=your-api-token
```

---

## 🚀 Usage

### Step 1 — Build the Knowledge Base

Run once to ingest Slack history and generate the vector store:

```bash
python main.py
```

This will produce:
- `raw_slack_extract.txt` — raw Slack messages
- `clean_threads.txt` — preprocessed threads
- `output.txt` — filtered valid threads
- `structured_output.txt` — LLM-generated Query/Solution pairs

### Step 2 — Run the Slack Bot

In `main.py`, swap the `__main__` block (comment out KB builder, uncomment bot runner):

```python
if __name__ == "__main__":
    handler = SocketModeHandler(app, SLACK_APP_TOKEN)
    print("⚡ Slack bot is running...")
    handler.start()
```

Then run:

```bash
python main.py
```

### Querying the Bot

Mention the bot in your Slack channel:

```
@YourBot How do I reset my API key?
```

The bot will retrieve relevant past solutions and respond in the thread.

---

## 🧠 Tech Stack

| Component | Technology |
|---|---|
| LLM | Gemma 4 31B (via AI Hub, OpenAI-compatible API) |
| LLM Framework | LangChain |
| Vector Store | FAISS |
| Embeddings | FastEmbed |
| Slack Integration | Slack Bolt (Socket Mode) |
| Language | Python |

---

## 📌 Notes

- The bot only replies when directly `@mentioned`.
- Threads with fewer than 2 valid messages are skipped during ingestion.
- If the LLM cannot extract a resolution from a thread, it is marked `SKIP` and excluded from the knowledge base.
- `verify=False` is set on HTTP requests — **replace with proper SSL verification in production**.
