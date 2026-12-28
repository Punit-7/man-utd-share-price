from ollama import chat

response = chat(
    model="llama3.2:3b",
    messages=[{"role": "user", "content": "In one sentence, what is a share price?"}],
    options={"temperature": 0},
)
print(response.message.content)
print("tokens in:", response.prompt_eval_count, "tokens out:", response.eval_count)
