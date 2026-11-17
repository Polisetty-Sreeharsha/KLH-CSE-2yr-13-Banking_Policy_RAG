# Banking Policy Question Answering using RAG with Citations
# About the Project

Banking policies and guidelines can sometimes be difficult to understand. Customers often have to go through lengthy documents to find answers to simple questions about account requirements, transaction charges, loan policies, interest rates and other banking services.
This project aims to solve that problem by building an AI-powered Banking Policy Question Answering System using Retrieval-Augmented Generation (RAG).

Users can ask questions in simple, natural language, and the system retrieves relevant information from banking policy documents to generate clear and meaningful answers.
One of the main highlights of this project is source-based citations. Along with every answer, the system aims to display the source document and relevant page number so users can verify the information themselves.

# Project Objective
The main objective is to make banking information easier to access and understand by allowing users to interact with banking policy documents through an AI-powered question-answering system.
Instead of manually searching through multiple pages of documents, users can simply ask a question and get an answer supported by relevant banking policies.

# How It Works
The system follows a Retrieval-Augmented Generation (RAG) approach.

Document Collection: Collect relevant banking policy documents in PDF format.
Text Extraction: Extract text from the uploaded PDF documents.
Text Chunking: Divide large documents into smaller, manageable sections.
Embedding Generation: Convert text sections into numerical representations called embeddings.
Vector Storage: Store the embeddings in a vector database.
Question Processing: Accept a user's question and convert it into an embedding.
Information Retrieval: Retrieve the most relevant sections from the stored documents.
Answer Generation: Provide the retrieved information to an LLM to generate a clear answer.
Citation Generation: Display the answer along with its supporting document and page references

# Project Architecture
The planned architecture follows this flow:

Banking Policy PDFs → Text Extraction → Text Chunking → Embeddings → Vector Database → Retrieval → LLM → Answer with Citations
The RAG pipeline helps the system generate answers based on the retrieved banking information rather than relying only on the LLM's pre-trained knowledge.

#  Project Information
Course: Generative AI (25CS2207E)
Academic Year: 2026–2027
Institution: KLH University



