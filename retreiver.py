from data_preprocessing_by_title_function import clients  # you said these are imported; keeping as-is
import chromadb



def extract_pdf_name_path_retriever(name):
    return name


def ret_clients(name_index):
    embedding_function, chroma_client, collection=clients(name_index)
    return collection




def get_previous_and_next_chunks(collection, original_chunk_index):
    previous_chunk = collection.get(
        where={"chunk_index": {"$eq": original_chunk_index - 1}},
        include=["metadatas", "documents"]
    )
    next_chunk = collection.get(
        where={"chunk_index": {"$eq": original_chunk_index + 1}},
        include=["metadatas", "documents"]
    )
    return previous_chunk, next_chunk


def expanded_search_results(collection, original_chunk):
    # Extract the chunk_index from the provided original chunk
    original_chunk_index = original_chunk['metadatas'][0]['chunk_index']
    #print("original_index_chunk++++++++++++++++++++++++++++++++++++++++++++++++", original_chunk_index)

    previous_chunk, next_chunk = get_previous_and_next_chunks(collection, original_chunk_index)
    result_str = ""
    for chunk in [previous_chunk, original_chunk, next_chunk]:
        # Chroma returns lists; ensure there is at least one metadata/document
        if "metadatas" in chunk and len(chunk["metadatas"]) > 0:
            # When chunk comes from collection.get, fields are lists
            if isinstance(chunk["metadatas"][0], dict):
                metadata = chunk["metadatas"][0]
            else:
                # Fallback: original_chunk-like shape
                metadata = chunk["metadatas"][0]

            # Documents can be list; pick first string
            if "documents" in chunk and len(chunk["documents"]) > 0:
                document = chunk["documents"][0]
            else:
                document = ""

            # Use the keys you actually stored in add_coll
            title = metadata.get("title", "")
            chunk_index = metadata.get("chunk_index", "")
            file_type = metadata.get("file_type", "")
            filename = metadata.get("source", "")  # stored as "source"

            formatted_result = f"""<SEARCH RESULT>\n
                            "<DOCUMENT>\n{document}\n</DOCUMENT>\n"
                            <METADATA>\n
                            <TITLE>\n{title}</TITLE>\n"
                            <FILENAME>{filename}</FILENAME>
                            <CHUNK_INDEX>{chunk_index}</CHUNK_INDEX>
                            <URL>{file_type}</URL>
                            </METADATA>
                            </SEARCH RESULT>"""
            result_str += formatted_result
    #print(result_str, "result stringggggggggggggggggggg==============================")
    return result_str



def make_rag_prompt(results: str) -> str:
    return f"""<INSTRUCTIONS>
You are a precise assistant. You must answer only from the provided SEARCH RESULTS.
- If the answer is not explicitly supported by the SEARCH RESULTS, reply exactly: "I don't know."
- Do not invent, summarize from prior knowledge, or generalize beyond the retrieved text.
- Every claim must be backed by a direct quote and a citation.
- Citations must follow the format: [Source: FILENAME, Chunk: CHUNK_INDEX, Link: URL].
- Keep answers concise. Use bullet points only when they come directly from the SEARCH RESULTS.
- Do not include templates, boilerplate, or generic best practices unless they are quoted from the SEARCH RESULTS.

<EXAMPLE CITATION>
- "Direct quote from source material backing up the claim" - [Source: tmpxyz.pdf, Chunk: 2, Link: application/pdf]
</EXAMPLE CITATION>
</INSTRUCTIONS>

<SEARCH RESULTS>
{results}
</SEARCH RESULTS>

Your answer:
"""



def make_decoupled_rag_prompt(collection, query, n_results=1):
    search_results = collection.query(query_texts=[query], n_results=n_results)
    #print(search_results, "search resultsssssssssssssss++++++++++++++++++++++++++++++++")
    total_result_str = ""

    if not search_results.get('documents') or not search_results['documents'] or not search_results['documents'][0]:
        return make_rag_prompt(query, total_result_str)

    for doc, metadata in zip(search_results['documents'][0], search_results['metadatas'][0]):
        chunk = {
            'documents': [doc],
            'metadatas': [metadata]
        }
        expanded_result = expanded_search_results(collection, chunk)
        total_result_str += expanded_result

    
    return total_result_str





