from langchain_community.document_loaders import PDFPlumberLoader
from langchain_huggingface import ChatHuggingFace, HuggingFaceEndpoint
from langchain_core.prompts import PromptTemplate
from dotenv import load_dotenv
import os
from langchain_core.output_parsers import StrOutputParser
import re
from langgraph.checkpoint.memory import MemorySaver
from langgraph.graph import StateGraph, START, END, MessagesState
from models import summary_chain, summary_model_chain
from gtts import gTTs


load_dotenv()
HUGGINGFACEHUB_API_TOKEN=os.getenv("HUGGINGFACEHUB_API_TOKEN")

def load_doc(path):
   
    doc = PDFPlumberLoader(path).load()

    doc = "\n\n".join([d.page_content for d in doc])
    return doc

def summarise(doc_content:str) -> str:

    chunk_size = 4000

    if len(doc_content ) > chunk_size:
        doc_chunks=[]
        for i in range(len(doc_content) // chunk_size + 1):
            doc_chunks.append(
                doc_content[i:min(
                    i + chunk_size,
                    len(doc_content)
                )]
            )

        chunk_summary = []
        for chunk in doc_chunks:
            chunk_summary.append(summary_chain.invoke({"content":chunk}))

            # old_summary = summary_model_chain.invoke({"content": "\n\n".join(chunk_summary)})
            # summary= re.sub(r'<think>.*?</think>','', chunk_summary, flags= re.DOTALL).strip()
        return chunk_summary.strip()
    else:
        old_summary = summary_model_chain.invoke({"content": doc_content})
        summary= re.sub(r'<think>.*?</think>','', old_summary, flags= re.DOTALL).strip()
        return summary

# print(summarise(load_doc(r"C:\Users\nneka\Documents\lexiassist_ai\sample_notes\Photosynthesis.pdf")))

def setup_rag_system(path: str)->str:
    loader = load_doc(path)
    summary= summarise(loader)
    return summary

    


# display(Image(agent.get_graph(xray=True).draw_mermaid_png()))