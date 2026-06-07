## Context

Building a production-ready RAG system that allows users to upload documents and interact with them through natural language Q&A. The system must handle multiple document formats, provide accurate answers with source citations, and maintain conversation context. Current state is greenfield - no existing RAG infrastructure.

Key constraints:
- Must achieve RAGAS evaluation scores > 0.8 for production readiness
- OpenAI API for embeddings (text-embedding-3-small) and generation (GPT-4o-mini)
- Development environment uses Chroma; production can scale to Pinecone
- FastAPI backend with async/streaming support
- Streamlit frontend for rapid prototyping

## Goals / Non-Goals

**Goals:**
- Support PDF, DOCX, TXT, MD, CSV document formats with metadata extraction
- Implement hybrid retrieval (vector + BM25) with multi-query and reranking
- Generate answers with accurate source citations (filename + page number)
- Stream responses for real-time user feedback
- Maintain conversation history for contextual follow-ups
- Achieve RAGAS metrics > 0.8 (context precision, context recall, faithfulness, answer relevance)
- Deploy with Docker Compose for reproducible environments

**Non-Goals:**
- Real-time collaborative editing of documents
- User authentication and multi-tenancy (single-user system for now)
- Document versioning or change tracking
- Support for image/video content extraction (text-only)
- Production-scale horizontal scaling (single-instance deployment)

## Decisions

### Decision 1: Hybrid Retrieval Architecture (Vector + BM25)

**Choice:** Combine dense vector search (60% weight) with sparse BM25 (40% weight)

**Rationale:** 
- Vector search excels at semantic similarity but misses exact keyword matches
- BM25 captures precise terminology and named entities
- Weighted combination (60/40) balances semantic understanding with keyword precision
- Research shows hybrid approaches outperform single-method retrieval

**Alternatives considered:**
- Pure vector search: Simpler but misses exact matches (e.g., product codes, names)
- Pure BM25: Fast but lacks semantic understanding
- Equal weighting (50/50): Testing showed 60/40 performs better for document Q&A

### Decision 2: Multi-Query with Reranking Pipeline

**Choice:** Generate 3 query variations → retrieve candidates → rerank with cross-encoder → compress to top 5

**Rationale:**
- Multi-query increases recall by capturing different phrasings
- Cross-encoder reranking improves precision over bi-encoder similarity
- Compression to top 5 chunks optimizes LLM context window and cost
- Pipeline balances retrieval quality with generation performance

**Alternatives considered:**
- Single query: Simpler but lower recall for ambiguous questions
- No reranking: Faster but lower precision in final results
- Top 10 chunks: Better coverage but increases LLM cost and latency

### Decision 3: RecursiveCharacterTextSplitter (500/50)

**Choice:** 500 character chunks with 50 character overlap

**Rationale:**
- 500 chars balances granularity (precise citations) with context (coherent chunks)
- 50 char overlap prevents information loss at boundaries
- Fits well within embedding model context and retrieval window
- Aligns with lesson requirements and proven best practices

**Alternatives considered:**
- Larger chunks (1000+): Better context but less precise citations
- Smaller chunks (200-300): More precise but fragments context
- Semantic chunking: More complex, requires additional processing

### Decision 4: Chroma for Development, Pinecone-Ready for Production

**Choice:** Chroma vector store with abstraction layer for Pinecone migration

**Rationale:**
- Chroma is embedded, zero-config for local development
- Pinecone offers managed scaling, better performance for production
- Abstraction layer (repository pattern) allows swapping without code changes
- Start simple, scale when needed

**Alternatives considered:**
- Pinecone from start: Adds cost and complexity for development
- Chroma only: May not scale for production workloads
- Weaviate/Qdrant: Good options but Pinecone has better managed service

### Decision 5: Redis Semantic Caching

**Choice:** Cache query embeddings (24h TTL) and retrieval results (1h TTL) in Redis

**Rationale:**
- Query embeddings are expensive (API calls) and reusable
- Retrieval results are compute-intensive and frequently repeated
- Different TTLs: embeddings stable longer, results invalidated by new documents
- Redis provides fast lookup and automatic expiration

**Alternatives considered:**
- No caching: Simpler but higher latency and API costs
- In-memory cache: Faster but lost on restart, no shared state
- Longer TTLs: Better hit rate but stale results after document updates

### Decision 6: Streamlit Frontend

**Choice:** Streamlit for UI with FastAPI backend

**Rationale:**
- Rapid prototyping with minimal frontend code
- Built-in support for file uploads, chat interface, streaming
- Python-native, easy integration with backend
- Sufficient for capstone project requirements

**Alternatives considered:**
- Next.js: More professional but higher development time
- Pure HTML/JS: More control but requires more frontend work
- Gradio: Similar to Streamlit but less flexible for custom layouts

### Decision 7: Citation Format with Source Markers

**Choice:** Format context with [Source 1], [Source 2] markers; LLM generates inline citations [1], [2]; append citation list with metadata

**Rationale:**
- Source markers in context guide LLM to cite correctly
- Inline citations maintain reading flow
- Citation list provides full metadata (filename, page) for verification
- Format is familiar to users from academic writing

**Alternatives considered:**
- Footnotes: Less readable in chat interface
- Hyperlinks: Requires document viewer integration
- No citations: Fails transparency requirement

### Decision 8: Conversation History (Last 3 Exchanges)

**Choice:** Store full conversation, use last 3 Q&A pairs for context

**Rationale:**
- 3 exchanges balance context awareness with token budget
- Reformulate new questions into standalone queries for better retrieval
- In-memory storage sufficient for single-session (Redis/DB for production)

**Alternatives considered:**
- Full history: Exceeds context window, increases cost
- No history: Loses conversational context
- Sliding window summary: More complex, may lose details

## Risks / Trade-offs

**[Risk]** OpenAI API rate limits or outages → **Mitigation:** Implement exponential backoff, retry logic, fallback to cached results

**[Risk]** Large PDF processing causes memory issues → **Mitigation:** Stream processing, chunk documents in batches, set file size limits (50MB)

**[Risk]** BM25 index grows large with many documents → **Mitigation:** Periodic index optimization, consider approximate BM25 for scale

**[Risk]** Cross-encoder reranking adds latency → **Mitigation:** Rerank only top 20 candidates, use async processing, consider caching reranked results

**[Risk]** Chroma persistence issues in production → **Mitigation:** Regular backups, clear migration path to Pinecone documented

**[Risk]** Citation accuracy depends on LLM following instructions → **Mitigation:** Strong system prompts, post-processing validation, RAGAS faithfulness metric

**[Risk]** Redis unavailable breaks caching → **Mitigation:** Graceful degradation, system continues without cache, log warnings

**[Trade-off]** Hybrid search complexity vs. accuracy: More moving parts but significantly better retrieval quality

**[Trade-off]** Streaming responses vs. citation formatting: Citations appear after full response, not inline during streaming

**[Trade-off]** Multi-query increases API calls: 3x embedding calls but better recall justifies cost

## Migration Plan

**Phase 1: Core Infrastructure**
1. Set up FastAPI backend with async support
2. Configure Chroma vector store
3. Implement document processing pipeline
4. Deploy with Docker Compose (backend, Chroma, Redis)

**Phase 2: Retrieval Pipeline**
1. Implement vector search
2. Add BM25 index and search
3. Integrate multi-query generation
4. Add cross-encoder reranking
5. Implement result compression

**Phase 3: Generation & Citations**
1. Implement context formatting with source markers
2. Integrate GPT-4o-mini with streaming
3. Add citation extraction and formatting
4. Implement conversation history

**Phase 4: Caching & Optimization**
1. Add Redis semantic caching
2. Implement cache invalidation logic
3. Add monitoring and metrics

**Phase 5: Frontend & Evaluation**
1. Build Streamlit UI (upload, chat, citations)
2. Implement RAGAS evaluation suite
3. Run evaluation and tune thresholds
4. Final testing and documentation

**Rollback Strategy:**
- Docker Compose allows quick rollback to previous image tags
- Chroma data persisted in volumes, can restore from backup
- Redis cache can be flushed without data loss (regenerates on miss)

## Open Questions

1. **Document size limits:** What's the maximum file size we should support? (Proposed: 50MB)
2. **Collection management:** Should users organize documents into collections, or single global collection? (Proposed: single collection for MVP, add collections later)
3. **Evaluation dataset:** Should we generate synthetic test questions or require manual curation? (Proposed: manual curation of 20-30 questions for quality)
4. **Production deployment:** Self-hosted or cloud platform (AWS/GCP/Azure)? (Proposed: Docker Compose on single VM for capstone, document cloud migration path)
5. **Multimodal support:** Priority for table/image extraction from PDFs? (Proposed: text-only for MVP, add as bonus feature if time permits)
