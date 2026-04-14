from query.query_engine import query_graph

def chat():
    """
    Initializes the interactive command-line interface looping mechanism.
    
    Spins up an infinite I/O scanner that pipes user prompts securely 
    into the Graph RAG engine until an exit condition is invoked.

    Returns:
        None (Blocking loop runs until broken).
    """
    print("Graph RAG AI Assistant (type 'exit' to quit)\n")

    while True:
        user_input = input("You: ")

        if user_input.lower() in ["exit", "q", "quit"]:
            break

        print("\nBot: Let me traverse the graph for you...")
        
        # Generates answer dynamically 
        answer = query_graph(user_input)

        # Print generative markdown wrapper
        print(f"\nBot: {answer}\n")


if __name__ == "__main__":
    chat()