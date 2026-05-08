import time
from pdf_rag import initialize_rag, retrieve_chunks
from local_llm import generate_response

# ---------------- Initialize Memory Once ----------------
print("Initializing AI Digital Memory...")
chunks, metadata, index = initialize_rag("documents")
print("Memory Ready!")

if __name__ == "__main__":

    while True:
        user_query = input("\nAsk a question (type 'exit' to quit): ")

        if user_query.lower() == "exit":
            break

        start_total = time.time()

        # -------- Retrieval --------
        retrieved_chunks, sources, retrieval_time = retrieve_chunks(
            user_query,
            chunks,
            metadata,
            index,
            top_k=2  # allow multi-document retrieval
        )

        answers = []

        # -------- Generation PER Document --------
        start_generation = time.time()

        for chunk, source in zip(retrieved_chunks, sources):
            prompt = f"Context: {chunk}\n\nInstruction: Summarize {source}"
            summary = generate_response(prompt)
            answers.append((source, summary))

        generation_time = time.time() - start_generation
        total_time = time.time() - start_total

        # -------- Output --------
        print("\n==============================")

        for source, summary in answers:
            print(f"\nSummary of {source}:")
            print(summary)

        print("\n------------------------------")
        print(f"Retrieval Time: {retrieval_time:.4f} sec")
        print(f"Generation Time: {generation_time:.4f} sec")
        print(f"Total Time: {total_time:.4f} sec")
        print("==============================")