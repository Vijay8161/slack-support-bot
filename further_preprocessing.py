import re
 
# Clean individual line
def clean_line(line):
    line = line.strip()
 
    # remove slack system noise
    noise_patterns = [
        "has joined the channel",
        "has renamed the channel"
    ]
 
    for noise in noise_patterns:
        if noise in line.lower():
            return None
 
    return line
 
 
# Check if thread is valid
def is_valid_thread(thread):
    has_user = any(line.startswith("User:") for line in thread)
    has_support = any(line.startswith("Support:") for line in thread)
 
    return has_user and has_support
 
 
# Process the txt file
def process_txt(input_array):
    output_file = "output.txt"
 
    processed_threads = []
 
    for thread in input_array:
        lines = thread.strip().split("\n")
 
        cleaned_lines = []
 
        for line in lines:
            line = clean_line(line)
 
            if not line:
                continue
 
            # keep only User / Support lines
            if line.startswith("User:") or line.startswith("Support:"):
                cleaned_lines.append(line)
 
        # validate thread
        if is_valid_thread(cleaned_lines):
            processed_threads.append("\n".join(cleaned_lines))

    # Save output
    with open(output_file, "w", encoding="utf-8") as f:
        for thread in processed_threads:
            f.write(thread + "\n\n" + "=" * 50 + "\n\n")
 
    print(f"Saved {len(processed_threads)} cleaned threads to {output_file}")
    return processed_threads
 
 