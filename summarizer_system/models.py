from langchain_core.prompts import PromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_huggingface import ChatHuggingFace, HuggingFaceEndpoint
import os
from dotenv import load_dotenv

HUGGINGFACEHUB_API_TOKEN= os.getenv("HUGGINGFACE_API_TOKEN")

print("models loading...")
model= HuggingFaceEndpoint(
        repo_id="facebook/bart-large-cnn",
        task="summarization",
        huggingfacehub_api_token=HUGGINGFACEHUB_API_TOKEN,
        temperature=0.3,
        repetition_penalty=1.03,
        provider = "auto",
        timeout=300

    )

prompt = PromptTemplate.from_template(
        "provide a helpful summary of the contents provided by the user: {content}")
summary_chain = prompt | model | StrOutputParser()

text_model= HuggingFaceEndpoint(
                repo_id="deepseek-ai/DeepSeek-R1",
                task= "conversational",
                do_sample=False,
                repetition_penalty=1.03,
                timeout=300

        )
        
    
    
chat= ChatHuggingFace(
        llm=text_model,
        temperature = 0)

summary_model_chain = prompt | chat | StrOutputParser()

print("models loaded")
