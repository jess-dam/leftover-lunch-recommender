from ollama import chat
from ollama import ChatResponse

MODEL = "gemma3"

def main(query: str):
    # check that query is valid and contains ingredients
    validity_res: ChatResponse = chat(model=MODEL, messages=[
    {
        'role': 'user',
        'content': f"Does this statement contain only valid food ingredients? If it does not, your job is to return the word 'False', otherwise returning the word 'True'."
    },
    ])

    if not bool(validity_res):
        print(f'The query {query} was not valid')
        return

    # if valid, make the recommendation and return
    recipe_res: ChatResponse = chat(model=MODEL, messages=[
    {
        'role': 'user',
        'content': query,
    },
    ])
    print(recipe_res)


if __name__ == "__main__":
    query = input("What ingredients do you have?")
    main(query)