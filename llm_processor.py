from aihubconfig import call_llm_api

def build_prompt(thread_text):
    return f"""
You are an expert support assistant.

Convert the following conversation into a structured query-resolution format.

Rules:
- Extract a clear query (problem statement)
- Extract ONLY the correct and useful solution
- Ignore irrelevant, incorrect, or partial responses
- If no proper solution exists, return: SKIP

Format strictly:

Query:
Solution:

Conversation:
{thread_text}
"""
 
def process_thread(thread_text):
    prompt = build_prompt(thread_text)
    response = call_llm_api(prompt)
    return response

def process_all_threads(clean_threads):
    structured_data = []

    for thread in clean_threads:
        result = process_thread(thread)

        # Skip bad outputs
        if "SKIP" in result:
            continue

        structured_data.append(result)

    return structured_data

def save_structured(data, filename="structured_output.txt"):
    with open(filename, "w", encoding="utf-8") as f:
        for item in data:
            f.write(item + "\n\n")