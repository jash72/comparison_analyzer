import requests


OLLAMA_URL = "http://localhost:11434/api/generate"
MODEL = "llama3.2:3b"


def explain_change(old_line, new_line):
    prompt = f"""
You are a senior infrastructure, system configuration, and log analysis expert.
Your task is to compare an OLD configuration/log line with a NEW configuration/log line and produce a precise technical explanation of the change.
========================
OLD LINE
========================
{old_line}
========================
NEW LINE
========================
{new_line}
========================
ANALYSIS REQUIREMENTS
========================
1. Identify exactly what changed between the OLD and NEW lines.
2. If a value changed, explicitly state:
   - the parameter/property that changed
   - the old value
   - the new value
3. If a setting was added, clearly state what was added.
4. If a setting was removed, clearly state what was removed.
5. If multiple values changed in the same line, mention all meaningful changes.
6. Preserve technical details such as:
   - IP addresses
   - hostnames
   - ports
   - usernames
   - dates and timestamps
   - file paths
   - URLs
   - configuration parameters
   - version numbers
   - numeric values
   - status codes
   - identifiers
7. Distinguish between:
   - value changes
   - additions
   - removals
   - timestamp changes
   - formatting-only changes
   - ordering changes
8. Do NOT assume the purpose or impact of a configuration unless it is explicitly evident from the lines.
9. Do NOT invent missing information.
10. Do NOT provide recommendations, troubleshooting steps, or solutions.
11. Do NOT repeat the entire OLD or NEW line unless necessary to explain the change.
12. Keep the explanation concise and suitable for displaying in an Excel cell.
========================
OUTPUT FORMAT
========================
Return exactly ONE concise technical sentence or, when multiple changes exist, a maximum of TWO sentences.
Use this style:
"Parameter X changed from OLD_VALUE to NEW_VALUE."
For additions:
"Parameter X was added with value NEW_VALUE."
For removals:
"Parameter X was removed."
For multiple changes:
"Parameter X changed from OLD_VALUE to NEW_VALUE, and parameter Y changed from OLD_VALUE to NEW_VALUE."
For timestamp-only changes:
"Timestamp changed from OLD_TIMESTAMP to NEW_TIMESTAMP."
For formatting-only changes:
"Only formatting changed; the underlying configuration values are unchanged."
For identical lines:
"No change."
Return ONLY the explanation.
Do not include labels such as "Explanation:", "Analysis:", or "Result:".
Do not use Markdown.
"""

    response = requests.post(
        OLLAMA_URL,
        json={
            "model": MODEL,
            "prompt": prompt,
            "stream": False
        },
        timeout=60
    )

    response.raise_for_status()

    data = response.json()

    return data["response"].strip()
