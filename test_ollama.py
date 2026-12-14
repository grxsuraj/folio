if __name__ == "__main__":
    from ollama import chat

    response = chat(
        model="qwen3:4b",
        messages=[
            {
                "role": "user",
                "content": "Explain overfitting in one simple sentence."
            }
        ]
    )

    print(response.message.content)
