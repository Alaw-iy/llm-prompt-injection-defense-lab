from ollama import chat

response = chat(
    model="llama3.2",
    messages=[
        {"role": "user", "content": "Responda em uma frase: o que é um chatbot?"}
    ],
)

print(response.message.content)