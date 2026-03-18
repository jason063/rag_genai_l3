import warnings
warnings.filterwarnings('ignore')

import chromadb
import os

from unstructured.partition.pdf import partition_pdf as unstructured_partition_pdf
from unstructured.documents.elements import Title, NarrativeText, Table
from unstructured.chunking.title import chunk_by_title


# filename = r"C:\Users\neerajkumar-sh\rag_gena1_l3\documents\employee_policy.pdf"


def extract_pdf_name_path(name, temp_pdf_path):
    return name, temp_pdf_path

    
def partition_pdf_loader(file_obj):
    resp = unstructured_partition_pdf(
        filename=file_obj,
        strategy="fast",
        infer_table_structure=False,
        languages=["eng"],
        unique_element_ids=True
    )
    return resp


def c_b_t(element):
    elements = [e for e in element if e.category not in {"Header", "Footer", "EmailAddress", "Uncategorizedtext"}]
    chunks = chunk_by_title(
        elements,
        # max_characters=1000,
        # new_after_n_chars=500,
        # overlap=100
    #combine_text_under_n_chars=0   
        )
    return chunks

def clients(name):
    embedding_function = chromadb.utils.embedding_functions.DefaultEmbeddingFunction()
    chroma_client =  chromadb.PersistentClient(path="./{name}")
    collection = chroma_client.get_or_create_collection(name=name + "_index", metadata={"hnsw:space": "cosine"})
    return embedding_function, chroma_client, collection


def add_coll(chunks, collection):
    # chunks = c_b_t()
    for index, ch in enumerate(chunks):
        text = getattr(ch, "text", "")
        #print("add_coll")
        meta = getattr(ch, "metadata", {})
        #print(meta)
        page = getattr(meta, "page_number", None)
        #print(page)
        title = getattr(meta, "section", None) or getattr(meta, "Title", None) or getattr(meta, "Section", None)
        #print(title)
        filename = getattr(meta, "filename", None)
        #print(filename)
        file_type = getattr(meta, "filetype", None)
        #print(file_type)
        last_modified = getattr(meta, "last_modified", None)

        # Convert to serializable values
        page_val = str(page) if page is not None else ""
        title_val = str(title) if title is not None else ""
        filename_val = str(filename) if filename is not None else ""
        file_type_val = str(file_type) if file_type is not None else ""
        last_modified_val = str(last_modified) if last_modified is not None else ""

        collection.add(
            ids=[f"{filename_val}_chunk_{index}"],
            documents=[text],
            metadatas=[{
                "source": filename_val,
                "chunk_index": index,
                "title": title_val,
                "file_type": file_type_val,
                "last_modified": last_modified_val,
                "page": page_val
            }]
        )

    return "collection added"

#print(hcl_collection)


def main(name, temp_pdf_path):
    # name, file_object=extract_name(uploaded_files)
    #print("++++++++",name)
    #url = file_object._file_urls['file_id']
    #print("+++++++++++++++++++++++++++++",url) 
    #name, file_object=extract_name(uploaded_files)
    name, temp_pdf_path=extract_pdf_name_path(name, temp_pdf_path)
    element = partition_pdf_loader(temp_pdf_path)
    
    # print("+++++++element",element)
    chunks = c_b_t(element)
    # print("++++++++chunks", chunks)
    embedding_function, chroma_client, collection=clients(name)
    result=add_coll(chunks, collection)
    print(result)



# def populate_rag_query(query, n_results=1):
#     search_results = collection.query(query_texts=[query], n_results=1)
    
#     original_chunk = {
#             "metadatas": [search_results["metadatas"][0][0]],
#             "documents": [search_results["documents"][0][0]],
#             "ids": [search_results["ids"][0][0]],
#         }
#     result_str = expanded_search_results(original_chunk)
#     print("+++++++++++++++++++++++++++++++++++",result_str)

#     return result_str



#print(make_rag_prompt(query="help me with hcl bribery policy"))

# def make_rag_prompt(query, results):
#     return f"""<INSTRUCTIONS>
#     ## YOUR SOLUTION HERE ##
#    <EXAMPLE CITATION>
#    Answer to the user query in your own words, drawn from the search results.
#    - "Direct quote from source material backing up the claim" - [Source: Title, Author, Chunk: chunk index, Link: url]
#    </EXAMPLE CITATION>
#    </INSTRUCTIONS>

#     <USER QUERY>
#     {query}
#     </USER QUERY>

#     <SEARCH RESULTS>
#     {results}
#     </SEARCH RESULTS>
    
#     Your answer:"""

# for i,ch in enumerate(chunks):
#     text = getattr(ch, "text", "")
#     meta = getattr(ch, "metadata",{})
#     page = getattr(meta, "page_number",None)
#     title= getattr(meta, "section",None) or getattr(meta, "Title",None) or getattr(meta, "Section",None)
#     filename= getattr(meta, "filename",None)
#     doc = {
#         "id": f"{filename}_chunk_{i}",
#         "content": text,
#         "metadata":{
#             "title":title,
#             "filename": getattr(meta,"filename",None),
#             "file_type":getattr(meta,"filetype",None),
#             "last_modified":getattr(meta, "last_modified", None),
#             "page":page
#         }

#     }
#     document.append(doc)



# print(resp)

# from collections import defaultdict

# data = defaultdict(list)

# category=[]
# for e in resp:
#     data[e.category].append(e.text)

# print(data)



# print(resp[Title])
# print(resp.elements.text)
# print(resp.elements.NarrativeText)

# elements.NarrativeText
# print(resp)

# elements = resp
# for each in elements:
#     print(each)

# data={}
# title=[]
# for r in resp:
#     if r.category not in {"Header", "Footer", "EmailAddress", "Uncategorizedtext"} and not in title:
#         data[r.category] = r.text
#         if r.category == "Title":
#             break

# combine_text_under_n_chars=350,   # small fragments under titles get merged
# max_characters=3000



# print(elements)






#ch.metadata.Title,
# for ch in elements:
#     print( "text", ch.metadata.section)

# print(type(chunks), len(chunks))

# print("title++++",chunks.metadata.Title, "text+++++++",chunks.text)



# doc={}
# for chunk in chunks:
#     print(type(chunk))
#     print("metadata", chunk.metadata.Title)
#     print("\n\n" + "-"*80)


## YOUR SOLUTION HERE ##
# Instantiate a Chroma client



# def populate_rag_query(query, n_results=1):
#     search_results = collection.query(query_texts=[query], n_results=n_results)
#     result_str = ""
#     for idx, result in enumerate(search_results["documents"][0]):
#         metadata = search_results["metadatas"][0][idx]
#         formatted_result = f"""<SEARCH RESULT>
#         <DOCUMENT>{result}</DOCUMENT>
#         <METADATA>
#         <TITLE>{metadata['title']}</TITLE>
#         <AUTHOR>{metadata['author']}</AUTHOR>
#         <CHUNK_IDX>{metadata['chunk_idx']}</CHUNK_IDX>
#         <URL>{metadata['source_url']}</URL>
#         </METADATA>
#         </SEARCH RESULT>"""
#         result_str += formatted_result
#     return result_str

# print(populate_rag_query())

# def make_rag_prompt(query, results):
#     return f"""<INSTRUCTIONS>
#     ## YOUR SOLUTION HERE ##
#    <EXAMPLE CITATION>
#    Answer to the user query in your own words, drawn from the search results.
#    - "Direct quote from source material backing up the claim" - [Source: Title, Author, Chunk: chunk index, Link: url]
#    </EXAMPLE CITATION>
#    </INSTRUCTIONS>

#     <USER QUERY>
#     {query}
#     </USER QUERY>

#     <SEARCH RESULTS>
#     {results}
#     </SEARCH RESULTS>
    
#     Your answer:"""

## YOUR SOLUTION HERE ##
# Create a new collection named "llama_chunks"
# collection = chroma_client.create_collection(name="llama_chunks", metadata={"hnsw:space": "cosine"})

# # Iterate over the langchain_chunks using a for loop and enumerate
# for index, chunk in enumerate(langchain_chunks):
#     # Add a new document to the collection
#     collection.add( 
#         ids=[f"chunk_{index}"],  
#         documents=chunk,  
#         metadatas=[{"source": "https://en.wikipedia.org/wiki/Llama",
#                     "chunk_index": index}] 
#     )

## YOUR SOLUTION HERE ##
# results = collection.query(query_texts=["What is a llama?"],n_results=1)

# print(results)



# def get_previous_and_next_chunks(chunk_idx):
#     ## YOUR SOLUTION HERE ##
#     previous_chunk = collection.get(where={"chunk_idx": { "$eq": chunk_idx - 1}})
#     next_chunk = collection.get(where={"chunk_idx": { "$eq": chunk_idx + 1}})
#     return previous_chunk, next_chunk


# def expanded_search_results(original_chunk):
#     ## YOUR SOLUTION HERE ##
#     #original_demo_chunk = original_demo_chunk.get('documents')
#     #document = original_chunk['documents']
#     #doc=chunk.get('documents')
#     #print("++++++++++++++++++++++chunk",chunk)
#     #print("+++++++++++++++++++doc", doc)
#     original_chunk_idx = original_chunk['metadatas'][0]['chunk_idx']
#     #print("+++++++++++++++++++++", original_chunk_idx)
#     previous_chunk, next_chunk = get_previous_and_next_chunks(original_chunk_idx)
#     result_str = ""
#     for chunk in [previous_chunk, original_chunk, next_chunk]:
#         if len(chunk["metadatas"])>0:
#             metadata = chunk["metadatas"][0]
#             ## YOUR SOLUTION HERE ##
#             document = chunk["documents"]
#             title = metadata['title']
#             chunk_idx = metadata['chunk_idx']
#             author = metadata['author']
#             source_url = metadata['source_url']
#             formatted_result = f"""<SEARCH RESULT>
#             <DOCUMENT>
#             {document}
#             </DOCUMENT>
#             <METADATA>
#             <TITLE>
#             {title}
#             </TITLE>
#             <AUTHOR>
#             {author}
#             </AUTHOR>
#             <CHUNK_IDX>
#             {chunk_idx}
#             </CHUNK_IDX>
#             <URL>
#             {source_url}
#             </URL>
#             </METADATA>
#             </SEARCH RESULT>"""
#             result_str += formatted_result
#     return result_str

# def make_decoupled_rag_prompt(query, n_results=1):
#     search_results = collection.query(query_texts=[query], n_results=n_results)
#     total_result_str = ""
#     for doc, metadata in zip(search_results['documents'][0], search_results['metadatas'][0]):
#         chunk = {
#             'documents': [doc],
#             'metadatas': [metadata]
#         }
#         expanded_result = expanded_search_results(chunk)
#         total_result_str += expanded_result
#     rag_prompt = make_rag_prompt(query, total_result_str)
#     return rag_prompt


# for i,ch in enumerate(chunks):
#     text = getattr(ch, "text", "")
#     meta = getattr(ch, "metadata",{})
#     page = getattr(meta, "page_number",None)
#     title= getattr(meta, "section",None) or getattr(meta, "Title",None) or getattr(meta, "Section",None)
#     filename= getattr(meta, "filename",None)
#     doc = {
#         "id": f"{filename}_chunk_{i}",
#         "content": text,
#         "metadata":{
#             "title":title,
#             "filename": getattr(meta,"filename",None),
#             "file_type":getattr(meta,"filetype",None),
#             "last_modified":getattr(meta, "last_modified", None),
#             "page":page
#         }

#     }
#     document.append(doc)

# print(document[4])

# Inspect results
# for i, ch in enumerate(chunks, 1):
#     # Each `ch` is a chunk object with text and metadata
#     text = getattr(ch, "text", str(ch))  # most versions expose `.text`
#     meta = getattr(ch, "metadata", {})
#     print(f"\n--- Chunk {i} ---")
#     print(text[:400] + ("..." if len(text) > 400 else ""))