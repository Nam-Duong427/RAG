## ADDED Requirements

### Requirement: Cache query embeddings
The system SHALL cache embeddings for user queries to avoid redundant API calls.

#### Scenario: Cache new query embedding
- **WHEN** system generates embedding for query
- **THEN** embedding is stored in Redis with query text as key

#### Scenario: Retrieve cached embedding
- **WHEN** user submits previously seen query
- **THEN** system retrieves embedding from cache instead of calling API

#### Scenario: Set cache expiration
- **WHEN** storing query embedding
- **THEN** cache entry expires after 24 hours

### Requirement: Cache semantically similar queries
The system SHALL recognize and cache results for semantically similar queries.

#### Scenario: Detect similar query
- **WHEN** new query is semantically similar to cached query (similarity > 0.95)
- **THEN** system returns cached results

#### Scenario: Compare query embeddings
- **WHEN** checking for similar queries
- **THEN** system compares embedding of new query against cached query embeddings

### Requirement: Cache retrieval results
The system SHALL cache retrieved chunks for frequently asked questions.

#### Scenario: Cache retrieval results
- **WHEN** retrieval completes for query
- **THEN** system stores retrieved chunks in Redis with query hash as key

#### Scenario: Return cached results
- **WHEN** semantically similar query is detected
- **THEN** system returns cached chunks without performing retrieval

### Requirement: Invalidate cache on document changes
The system SHALL invalidate relevant cache entries when documents are added or removed.

#### Scenario: Clear cache on new document upload
- **WHEN** user uploads new document
- **THEN** system clears all cached retrieval results

#### Scenario: Preserve query embedding cache
- **WHEN** documents change
- **THEN** system keeps query embedding cache intact

### Requirement: Configure cache TTL
The system SHALL allow configuration of cache time-to-live values.

#### Scenario: Set embedding cache TTL
- **WHEN** configuring cache
- **THEN** embedding cache TTL is configurable (default 24 hours)

#### Scenario: Set result cache TTL
- **WHEN** configuring cache
- **THEN** retrieval result cache TTL is configurable (default 1 hour)

### Requirement: Monitor cache performance
The system SHALL track cache hit rates for monitoring.

#### Scenario: Log cache hits
- **WHEN** cache returns result
- **THEN** system increments cache hit counter

#### Scenario: Log cache misses
- **WHEN** cache lookup fails
- **THEN** system increments cache miss counter

### Requirement: Handle Redis connection failures
The system SHALL gracefully degrade when Redis is unavailable.

#### Scenario: Redis unavailable
- **WHEN** Redis connection fails
- **THEN** system continues without caching and logs warning

#### Scenario: Retry Redis connection
- **WHEN** Redis connection is lost
- **THEN** system attempts reconnection with exponential backoff
