import re

# Clean Slack text
def clean_text(text):
    text = re.sub(r"<.*?>", "", text)
    text = re.sub(r"\s+", " ", text)
    return text.strip() 


# Format a single thread into conversation
def format_thread(messages):
    formatted = []

    for i, msg in enumerate(messages):
        text = clean_text(msg.get("text", ""))

        if not text:
            continue

        # First message = user, rest = support
        role = "User" if i == 0 else "Support"

        formatted.append(f"{role}: {text}")

    return "\n".join(formatted)

# Process all threads
def preprocess_threads(threads):
    processed = []

    for thread_id, messages in threads.items():
        thread_text = format_thread(messages)
        processed.append(thread_text)
    save_clean_data(processed)
    return processed


# Save cleaned threads
def save_clean_data(data, filename="clean_threads.txt"):
    with open(filename, "w", encoding="utf-8") as f:
        for item in data:
            f.write(item + "\n\n" + "="*50 + "\n\n")
