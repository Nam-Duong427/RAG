## 1. Project Setup

- [x] 1.1 Create project directory structure (backend, frontend, docker)
- [x] 1.2 Initialize FastAPI backend with async support
- [x] 1.3 Set up Python virtual environment and requirements.txt
- [x] 1.4 Configure environment variables (.env file for API keys)
- [x] 1.5 Create Docker Compose configuration (backend, Chroma, Redis)
- [x] 1.6 Set up Chroma vector store with persistence
- [x] 1.7 Configure Redis for caching
- [x] 1.8 Create basic FastAPI health check endpoint

## 2. Document Processing Module

- [x] 2.1 Implement document loader for PDF files (PyPDF2 or pdfplumber)
- [x] 2.2 Implement document loader for DOCX files (python-docx)
- [x] 2.3 Implement document loader for TXT/MD files
- [x] 2.4 Implement document loader for CSV files
- [x] 2.5 Add file format validation and error handling
- [x] 2.6 Implement RecursiveCharacterTextSplitter (500 chunk size, 50 overlap)
- [x] 2.7 Extract and attach metadata (filename, file type, page number)
- [x] 2.8 Implement page number extraction for PDF documents
- [x] 2.9 Create document upload API endpoint (POST /api/documents)
- [x] 2.10 Generate embeddings using text-embedding-3-small
- [ ] 2.11 Index chunks to Chroma with metadata
- [ ] 2.12 Add retry logic with exponential backoff for embedding API
- [ ] 2.13 Implement file size limit validation (50MB)

## 3. Vector Search Implementation

- [ ] 3.1 Create vector search function using Chroma similarity search
- [ ] 3.2 Implement cosine similarity retrieval
- [ ] 3.3 Add collection filtering support
- [ ] 3.4 Configure retrieval to return top 10 results
- [ ] 3.5 Extract and preserve metadata from search results

## 4. BM25 Search Implementation

- [ ] 4.1 Install and configure rank-bm25 library
- [ ] 4.2 Build BM25 index from document chunks
- [ ] 4.3 Implement BM25 search function
- [ ] 4.4 Add stopword filtering
- [ ] 4.5 Configure BM25 to return top 10 results

## 5. Hybrid Retrieval Pipeline

- [ ] 5.1 Implement hybrid search combining vector (60%) and BM25 (40%)
- [ ] 5.2 Create score normalization for both search methods
- [ ] 5.3 Implement result merging with weighted combination
- [ ] 5.4 Add deduplication logic for merged results
- [ ] 5.5 Implement multi-query generation (3 variations using LLM)
- [ ] 5.6 Execute retrieval for all query variations
- [ ] 5.7 Merge results from multiple queries

## 6. Reranking and Compression

- [ ] 6.1 Install and configure cross-encoder model (e.g., cross-encoder/ms-marco-MiniLM-L-6-v2)
- [ ] 6.2 Implement reranking function for top 20 candidates
- [ ] 6.3 Sort results by reranking scores
- [ ] 6.4 Implement context compression to top 5 chunks
- [ ] 6.5 Preserve all metadata through reranking pipeline

## 7. Context Formatting and Citations

- [ ] 7.1 Implement context formatter with source markers [Source 1], [Source 2]
- [ ] 7.2 Include filename and page number in source markers
- [ ] 7.3 Create system prompt instructing LLM to cite sources
- [ ] 7.4 Implement citation extraction from LLM response
- [ ] 7.5 Format citation list with [1] filename (page X) format
- [ ] 7.6 Create citation data structure for frontend rendering

## 8. Answer Generation with Streaming

- [ ] 8.1 Integrate OpenAI GPT-4o-mini API
- [ ] 8.2 Implement streaming response handler
- [ ] 8.3 Create chat API endpoint with streaming (POST /api/chat)
- [ ] 8.4 Format context and conversation history for LLM
- [ ] 8.5 Handle streaming errors gracefully
- [ ] 8.6 Implement response length guidelines in prompt

## 9. Conversation History

- [ ] 9.1 Create in-memory conversation store (dict or list)
- [ ] 9.2 Implement conversation history storage (question + answer pairs)
- [ ] 9.3 Retrieve last 3 exchanges for context
- [ ] 9.4 Implement question contextualization using conversation history
- [ ] 9.5 Create clear history API endpoint (DELETE /api/chat/history)
- [ ] 9.6 Add conversation history to chat API response

## 10. Semantic Caching

- [ ] 10.1 Create Redis client with connection pooling
- [ ] 10.2 Implement query embedding caching (24h TTL)
- [ ] 10.3 Implement retrieval result caching (1h TTL)
- [ ] 10.4 Create cache key generation (hash of query)
- [ ] 10.5 Implement semantic similarity check for cached queries (threshold 0.95)
- [ ] 10.6 Add cache invalidation on document upload
- [ ] 10.7 Implement cache hit/miss logging
- [ ] 10.8 Add graceful degradation when Redis unavailable
- [ ] 10.9 Implement Redis reconnection with exponential backoff

## 11. RAGAS Evaluation

- [ ] 11.1 Install RAGAS framework
- [ ] 11.2 Create evaluation dataset (20-30 test questions with ground truth)
- [ ] 11.3 Implement context precision metric calculation
- [ ] 11.4 Implement context recall metric calculation
- [ ] 11.5 Implement faithfulness metric calculation
- [ ] 11.6 Implement answer relevance metric calculation
- [ ] 11.7 Create evaluation runner script
- [ ] 11.8 Generate evaluation report with metric scores
- [ ] 11.9 Identify and log questions below 0.8 threshold
- [ ] 11.10 Create evaluation API endpoint (POST /api/evaluate)

## 12. Streamlit Frontend

- [ ] 12.1 Initialize Streamlit application
- [ ] 12.2 Create document upload widget with multi-file support
- [ ] 12.3 Display upload progress bar
- [ ] 12.4 Show uploaded documents list with metadata
- [ ] 12.5 Implement document deletion functionality
- [ ] 12.6 Create chat interface with message history
- [ ] 12.7 Implement chat input with Enter to submit, Shift+Enter for new line
- [ ] 12.8 Display streaming responses in real-time
- [ ] 12.9 Render inline citations as superscript [1], [2]
- [ ] 12.10 Display citation list below answers
- [ ] 12.11 Add citation tooltips with filename and page number
- [ ] 12.12 Implement clear conversation button with confirmation
- [ ] 12.13 Add copy answer to clipboard functionality
- [ ] 12.14 Show system connection status indicator
- [ ] 12.15 Implement responsive layout (desktop and mobile)

## 13. API Integration

- [ ] 13.1 Create API client in Streamlit for backend communication
- [ ] 13.2 Implement document upload API call
- [ ] 13.3 Implement chat API call with streaming
- [ ] 13.4 Implement clear history API call
- [ ] 13.5 Implement document list API call (GET /api/documents)
- [ ] 13.6 Implement document delete API call (DELETE /api/documents/{id})
- [ ] 13.7 Add error handling and user-friendly error messages

## 14. Docker Deployment

- [ ] 14.1 Create Dockerfile for FastAPI backend
- [ ] 14.2 Create Dockerfile for Streamlit frontend
- [ ] 14.3 Configure Docker Compose with all services (backend, frontend, Chroma, Redis)
- [ ] 14.4 Set up volume mounts for data persistence
- [ ] 14.5 Configure environment variables in docker-compose.yml
- [ ] 14.6 Add health checks for all services
- [ ] 14.7 Test full stack deployment with docker-compose up

## 15. Testing and Validation

- [ ] 15.1 Test document upload for all supported formats
- [ ] 15.2 Test chunking and metadata extraction
- [ ] 15.3 Test vector search retrieval
- [ ] 15.4 Test BM25 search retrieval
- [ ] 15.5 Test hybrid search with reranking
- [ ] 15.6 Test answer generation with citations
- [ ] 15.7 Test conversation history and contextualization
- [ ] 15.8 Test semantic caching hit/miss scenarios
- [ ] 15.9 Run RAGAS evaluation and verify scores > 0.8
- [ ] 15.10 Test streaming responses in frontend
- [ ] 15.11 Test citation rendering and tooltips
- [ ] 15.12 Test error handling (invalid files, API failures, Redis down)
- [ ] 15.13 Test Docker deployment end-to-end

## 16. Documentation

- [ ] 16.1 Create README with project overview and setup instructions
- [ ] 16.2 Document API endpoints with request/response examples
- [ ] 16.3 Document environment variables and configuration
- [ ] 16.4 Create user guide for document upload and chat
- [ ] 16.5 Document RAGAS evaluation process
- [ ] 16.6 Add architecture diagram
- [ ] 16.7 Document deployment instructions
- [ ] 16.8 Add troubleshooting guide
