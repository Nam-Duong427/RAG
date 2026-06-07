## ADDED Requirements

### Requirement: Support multiple document formats
The system SHALL accept and process documents in PDF, DOCX, TXT, MD, and CSV formats.

#### Scenario: Upload PDF document
- **WHEN** user uploads a PDF file
- **THEN** system extracts text content and metadata

#### Scenario: Upload DOCX document
- **WHEN** user uploads a DOCX file
- **THEN** system extracts text content preserving structure

#### Scenario: Upload plain text document
- **WHEN** user uploads TXT or MD file
- **THEN** system processes text content directly

#### Scenario: Upload CSV document
- **WHEN** user uploads a CSV file
- **THEN** system processes tabular data as structured text

#### Scenario: Reject unsupported format
- **WHEN** user uploads unsupported file format
- **THEN** system returns error message listing supported formats

### Requirement: Chunk documents with metadata
The system SHALL split documents into chunks using RecursiveCharacterTextSplitter with 500 character chunk size and 50 character overlap, preserving metadata.

#### Scenario: Chunk document with metadata
- **WHEN** document is processed
- **THEN** system creates chunks with source filename, file type, page number, and collection metadata

#### Scenario: Maintain chunk overlap
- **WHEN** splitting document into chunks
- **THEN** each chunk overlaps with previous chunk by 50 characters

### Requirement: Generate embeddings for chunks
The system SHALL generate embeddings for each chunk using OpenAI text-embedding-3-small model.

#### Scenario: Embed text chunk
- **WHEN** chunk is created
- **THEN** system generates 1536-dimensional embedding vector

#### Scenario: Handle embedding API failure
- **WHEN** embedding API call fails
- **THEN** system retries up to 3 times with exponential backoff

### Requirement: Index chunks to vector store
The system SHALL store chunks and embeddings in Chroma vector database with metadata for retrieval.

#### Scenario: Store chunk in vector database
- **WHEN** chunk and embedding are ready
- **THEN** system indexes to Chroma with all metadata fields

#### Scenario: Create collection per upload
- **WHEN** user uploads document
- **THEN** system creates or uses existing collection for organization

### Requirement: Extract page numbers from PDFs
The system SHALL extract and preserve page numbers when processing PDF documents.

#### Scenario: Track page numbers in PDF
- **WHEN** processing PDF document
- **THEN** each chunk includes accurate page number metadata

#### Scenario: Handle multi-page chunks
- **WHEN** chunk spans multiple pages
- **THEN** metadata includes starting page number
