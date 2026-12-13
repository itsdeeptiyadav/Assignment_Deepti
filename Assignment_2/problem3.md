VECTOR DATABASE-
A vector database stores data as embeddings, which are lists of numbers that capture what a piece of text means, and finds results by similarity instead of exact keywords. If someone searches "how to get a refund", it can return a document titled "Return Policy" even though the two share no words.
A normal database can't do this well. LIKE '%refund%' misses paraphrases, and comparing a query against every stored vector costs O(N·d) per search, which gets slow once you have millions of vectors. So vector databases use approximate nearest neighbor (ANN) indexes. HNSW, for example, is a layered graph where the search starts with rough neighbors and hops toward closer ones, giving roughly O(log N) lookups. IVF clusters the vectors and only searches the nearest clusters. Both give up a little accuracy for a big gain in speed.
In a RAG system, documents are split into chunks, embedded, and stored along with metadata like source and department. When a user asks a question, it is embedded the same way, the closest chunks are retrieved, and they go to the LLM as context.
My example problem

Say I'm building an internal HR assistant for a mid-size company. There are about 2 million chunks with 768-dimensional embeddings, and people should only see documents they have permission for, so an intern shouldn't be able to pull up executive compensation policies. The company already runs PostgreSQL.
My choice: PostgreSQL with pgvector and an HNSW index
•	The size is manageable. 2M × 768 × 4 bytes is about 6 GB of raw vectors, a bit more with the index. That fits in memory on one machine, so I don't need a distributed system.
•	Permissions are the hard part, and SQL handles them well. Department and access-level checks are just a WHERE clause in the same query as the similarity search. In many dedicated vector databases, combining filters with vector search is clumsier.
•	It's one system instead of two. No new infrastructure and no syncing metadata between Postgres and a separate store. Backups, transactions, and access control already exist, and the team already knows how to run it.
