import os
from dotenv import load_dotenv

from slack_bolt import App
from slack_sdk import WebClient
from slack_bolt.adapter.socket_mode import SocketModeHandler
from customLLMWrapper import CustomCloudLLM
from further_preprocessing import process_txt
from preprocess import preprocess_threads

from llm_processor import process_all_threads, save_structured

# LangChain imports
from langchain_community.vectorstores import FAISS
from langchain.chains import RetrievalQA
from langchain_text_splitters import CharacterTextSplitter
from langchain_community.embeddings import FastEmbedEmbeddings


load_dotenv()

SLACK_BOT_TOKEN = os.getenv("SLACK_BOT_TOKEN")
SLACK_APP_TOKEN = os.getenv("SLACK_APP_TOKEN")

app = App(token=SLACK_BOT_TOKEN)

client = WebClient(token=os.getenv("SLACK_BOT_TOKEN"))

CHANNEL_ID = os.getenv("CHANNEL_ID")

def is_valid_message(msg):
    # filtering Deleted message
    if msg.get("subtype") == "tombstone":
        return False

    # filtering if it is a Slack system bot
    if msg.get("user") == "USLACKBOT":
        return False

    # if its Any bot message
    if msg.get("bot_id") is not None:
        return False

    # Hidden/system messages
    if msg.get("hidden"):
        return False

    # Empty text
    if not msg.get("text"):
        return False

    # Low-quality responses (optional but recommended)
    if "i don't know" in msg.get("text", "").lower():
        return False

    return True

def fetch_threaded_messages():
    response = client.conversations_history(channel=CHANNEL_ID)

    threads = {}

    for msg in response["messages"]:
        ts = msg["ts"]

        if msg.get("thread_ts") and msg["thread_ts"] != ts:
            continue

        replies = client.conversations_replies(
            channel=CHANNEL_ID,
            ts=ts
        )

        filtered_msgs = [
            m for m in replies["messages"]
            if is_valid_message(m)
        ]

        # Skipping useless threads
        if len(filtered_msgs) < 2:
            continue

        threads[ts] = sorted(
            filtered_msgs,
            key=lambda x: float(x["ts"])
        )
    write_to_file(threads) # writing to raw_slack_extract.txt
    return threads


def write_to_file(threads):
    with open("raw_slack_extract.txt", "w", encoding="utf-8") as f:
        for thread_id, messages in threads.items():
            f.write(f"Thread: {thread_id}\n")

            for msg in messages:
                f.write(f"{msg}\n")

            f.write("\n")

def load_documents():
    documents = []

    # Load from file
    with open("structured_output.txt", "r", encoding="utf-8") as file:
        documents.append(file.read())

    documents.extend([
        "RAG stands for Retrieval Augmented Generation.",
        "Slack bots can automate workflows and answer questions.",
        "AI is used in healthcare, finance, and education.",
        "LangChain helps build LLM-powered applications."
    ])

    return documents

def create_vectorstore(texts):
    text_splitter = CharacterTextSplitter(
        chunk_size=500,
        chunk_overlap=50
    )

    docs = text_splitter.create_documents(texts)

    embeddings = FastEmbedEmbeddings()

    vectorstore = FAISS.from_documents(docs, embeddings)

    return vectorstore

def create_qa_chain(vectorstore):
    url = os.getenv("AI_HUB_URL")
    api_key = os.getenv("AI_HUB_TOKEN")

    retriever = vectorstore.as_retriever()

    llm = CustomCloudLLM(
        url=url,
        api_key=api_key
    )

    qa_chain = RetrievalQA.from_chain_type(
        llm=llm,
        retriever=retriever,
        return_source_documents=True
    )

    return qa_chain

texts = load_documents()
vectorstore = create_vectorstore(texts)
qa_chain = create_qa_chain(vectorstore)

@app.event("app_mention")
def handle_message(body, say):
    event = body["event"]
    user_text = event["text"]

    thread_ts = event.get("thread_ts", event["ts"])

    try:
        cleaned_text = user_text.split(">")[-1].strip()
        print(f"User asked: {cleaned_text}")

        # response = qa_chain.run(cleaned_text)
        response = qa_chain.invoke({"query": cleaned_text})
        response = response["result"]

        say(text=response, thread_ts=thread_ts)

    except Exception as e:
        print(f"Error: {e}")
        say(text="Something went wrong. Check logs.", thread_ts=thread_ts)

@app.event("message")
def handle_message_events(body, say, logger):
    event = body.get("event", {})

    # Ignore bot messages
    if event.get("subtype") == "bot_message":
        return

    text = event.get("text", "")
    user = event.get("user")

    logger.info(f"Message from {user}: {text}")

    # if text:
    #     say(f"Hello <@{user}>, you said: {text}")

# UNCOMMENT THIS AND RUN TO BUILD KNOWLEDGE BASE 

if __name__ == "__main__":
    threads = fetch_threaded_messages()
    raw_threads = preprocess_threads(threads)
    clean_threads = process_txt(raw_threads)
    print("clean threads created")
    structured = process_all_threads(clean_threads)
    save_structured(structured)
    print("Structured knowledge generated!")

# THIS IS TO RUN SLACK BOT

# if __name__ == "__main__":
#     handler = SocketModeHandler(app, SLACK_APP_TOKEN)
#     print("⚡ Slack bot is running...")
#     handler.start()

