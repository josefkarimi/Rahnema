from langchain_ollama import OllamaLLM

llm = OllamaLLM(
    model="sqlcoder:latest",
    temperature=0.7,
    num_predict=256,
    # base_url="http://localhost:11434",
    # other params...
)

input_text = "The meaning of life is "
response = llm.invoke(input_text)
print(response)