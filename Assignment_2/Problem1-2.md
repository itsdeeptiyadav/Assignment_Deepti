1. I rate myself in LLM, Deep Learning, AI, ML as B (can code under super vision)

2. Think of an LLM chatbot as a restaurant. The LLM is the chef: brilliant, but it only cooks what it's handed. Everything else in the system exists to get the right order to the chef and the right plate back to the customer.

Frontend is the dining room. It's where users type, see replies stream in word by word, and scroll through past chats. I'd use React with TypeScript for production.

Backend API is the waiter. It takes the request, checks who you are, validates it, tracks your session, and passes it to the kitchen. Endpoints are simple: POST /chat, GET /history, POST /sessions, DELETE /sessions/{id}. I'd build it in FastAPI.

Orchestration layer is the head waiter or kitchen manager, and the real brain of the system. It builds the prompt, pulls in history, decides whether to retrieve documents or call a tool, picks which model to use, and handles retries. If someone asks 'What's my company's leave policy?', it realizes this is private knowledge, fetches the policy, and packs it into the prompt. LangChain or LangGraph usually fill this role.

LLM layer is the chef. It receives four things: a system prompt (the house rules), the user's question, conversation history, and any retrieved context. It could be GPT, Gemini, Mistral, or a self-hosted Llama.

Memory is the notebook. Short-term memory covers the current conversation. Long-term memory carries facts across conversations, like 'the user's name is Deepti'. These are related but separate: history is a raw log, while memory is distilled facts. I'd use Postgres or SQLite for storage and Redis for caching and sessions.

RAG is the cookbook the chef can check. LLMs don't know your private documents, so we ingest them first (load, chunk, embed, store in a vector DB like Chroma, FAISS, or Pinecone). At question time we embed the query, find the closest chunks, and hand them to the LLM. The model then answers from your data instead of guessing.

Tools and agents are the kitchen staff. Instead of only talking, the bot can act. For 'find my latest invoice and tell me the total', it recognizes it needs an invoice search tool, calls the API or database, gets the result, and the LLM phrases it naturally."