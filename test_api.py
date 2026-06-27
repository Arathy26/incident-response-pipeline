import os
from groq import Groq

client = Groq(api_key=os.environ.get("GROQ_API_KEY"))

def triage(incident_text):
    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        temperature=0,
        messages=[
            {"role": "user", "content": "An incident happened. " + incident_text + ". How severe is this? Answer with only ONE word, lowercase: high, medium, or low. No punctuation."}
        ]
    )
    answer = response.choices[0].message.content
    return answer

# Test it with two different incidents
print("Test 1:", triage("error: password leaked for 5 users"))
print("Test 2:", triage("info: button color slightly off on homepage"))