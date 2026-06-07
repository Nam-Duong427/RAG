## ADDED Requirements

### Requirement: Generate answers with source citations
The system SHALL generate answers using GPT-4o-mini and include citations referencing source documents.

#### Scenario: Answer with citations
- **WHEN** user asks question
- **THEN** system generates answer with inline citations [1], [2], etc.

#### Scenario: Include source metadata in citations
- **WHEN** answer references retrieved chunks
- **THEN** each citation includes filename and page number

#### Scenario: Format citation list
- **WHEN** answer is generated
- **THEN** system appends formatted citation list with [1] filename (page X), [2] filename (page Y)

### Requirement: Stream responses to user
The system SHALL stream LLM responses token-by-token for real-time user feedback.

#### Scenario: Stream answer tokens
- **WHEN** LLM generates response
- **THEN** system streams each token to frontend as it arrives

#### Scenario: Handle streaming errors
- **WHEN** streaming connection fails mid-response
- **THEN** system gracefully terminates and shows partial response with error message

### Requirement: Format context with source markers
The system SHALL format retrieved chunks with source markers before sending to LLM.

#### Scenario: Add source markers to context
- **WHEN** preparing context for LLM
- **THEN** each chunk is prefixed with [Source 1], [Source 2], etc.

#### Scenario: Include metadata in context
- **WHEN** formatting chunks
- **THEN** each source marker includes filename and page number

### Requirement: Prompt LLM to cite sources
The system SHALL include instructions in system prompt directing LLM to cite sources when using information.

#### Scenario: System prompt includes citation instructions
- **WHEN** sending request to LLM
- **THEN** system prompt instructs model to cite sources using [1], [2] format

#### Scenario: Prompt emphasizes accuracy
- **WHEN** constructing system prompt
- **THEN** instructions emphasize answering only from provided context

### Requirement: Handle questions without context
The system SHALL respond appropriately when question cannot be answered from retrieved documents.

#### Scenario: No relevant context available
- **WHEN** retrieved chunks are not relevant to question
- **THEN** system responds that information is not available in uploaded documents

#### Scenario: Partial information available
- **WHEN** context partially addresses question
- **THEN** system answers what it can and notes what information is missing

### Requirement: Support conversational follow-ups
The system SHALL understand follow-up questions in context of conversation history.

#### Scenario: Resolve pronoun references
- **WHEN** user asks "What about that?" after previous question
- **THEN** system resolves reference using conversation history

#### Scenario: Build on previous answers
- **WHEN** user asks follow-up question
- **THEN** system maintains context from previous exchanges

### Requirement: Limit response length
The system SHALL generate concise answers appropriate to question complexity.

#### Scenario: Concise answer for simple question
- **WHEN** question is straightforward
- **THEN** system generates focused answer under 200 words

#### Scenario: Detailed answer for complex question
- **WHEN** question requires comprehensive explanation
- **THEN** system provides detailed answer with multiple citations
