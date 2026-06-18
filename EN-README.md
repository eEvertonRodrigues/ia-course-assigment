# ChatBot Agro Multimodal

A multimodal conversational system built around large language models (LLMs), supporting Retrieval-Augmented Generation (RAG), persistent memory, web search, document processing, audio transcription, and image analysis.

## Overview

The system is composed of four primary layers:

1. Web Interface (Frontend)
2. Agent Orchestration (LangGraph)
3. AI Services (Groq)
4. Knowledge Storage and Retrieval (MongoDB + ChromaDB)

Users can interact with the application through text, audio, images, and documents. Uploaded content can be indexed into a vector database and later retrieved as contextual knowledge during conversations.

---

## Architecture

```text
Frontend (HTML/CSS/JS)
          │
          ▼
      Streamlit
          │
          ▼
      LangGraph
          │
 ┌────────┼────────┐
 ▼        ▼        ▼
LLM     Tools     Vector
Groq   & Search   Memory
```

### Conversation Flow

```text
User
  │
  ▼
Frontend
  │
  ▼
LangGraph
  │
  ├── Memory Retrieval
  ├── Vector Search (RAG)
  ├── Web Search
  └── LLM Invocation
           │
           ▼
       Response
```

---

## Technologies

### Orchestration

#### LangGraph

Responsible for defining the agent execution flow:

* Memory retrieval
* Tool execution
* Conversation state management
* Routing requests to the language model

#### LangChain

Used as the integration layer between:

* Language models
* Tools
* Vector databases
* Prompt templates

---

## AI Models

### Primary Model

```text
llama-3.3-70b-versatile
```

Responsibilities:

* Conversational interaction
* Reasoning
* Tool usage
* Context synthesis

### Auxiliary Model

```text
llama-3.1-8b-instant
```

Responsibilities:

* Information extraction
* Document summarization
* Auxiliary processing tasks

### Vision Model

```text
llama-3.2-90b-vision-preview
```

Responsibilities:

* Image analysis
* OCR
* Screenshot interpretation
* Visual description generation

### Speech-to-Text Model

```text
whisper-large-v3
```

Responsibilities:

* Audio transcription
* Voice message processing

---

## Data Persistence

### MongoDB

Stores structured application data:

* Conversations
* User settings
* File metadata
* Interface preferences

### ChromaDB

Stores vector embeddings for:

* Uploaded documents
* Long-term memory
* Semantic retrieval

Embedding model:

```text
sentence-transformers/all-MiniLM-L6-v2
```

---

## Memory System

The memory layer is divided into two categories.

### Conversational Memory

Stored in MongoDB.

Used for:

* Session history
* Conversation continuity

### Semantic Memory

Stored in ChromaDB.

Used for:

* Similarity-based retrieval
* Persistent user information
* Knowledge extracted from uploaded documents

Example:

```text
User: "My name is John."
```

The information is stored as semantic memory.

Later:

```text
User: "What is my name?"
```

The system queries the vector database and retrieves the previously stored information.

---

## Document Processing

Supported formats:

* PDF
* DOCX
* TXT

Processing pipeline:

```text
Upload
   │
   ▼
Text Extraction
   │
   ▼
Chunking
   │
   ▼
Embeddings
   │
   ▼
ChromaDB
```

Indexed content becomes part of the knowledge base available to the agent during retrieval.

---

## Image Processing

Processing pipeline:

```text
Image
   │
   ▼
Llama Vision Model
   │
   ▼
Description / OCR
   │
   ▼
Agent Context
```

The generated description is injected into the conversation context and can be used by the primary language model during response generation.

---

## Audio Processing

Processing pipeline:

```text
Audio
   │
   ▼
Whisper
   │
   ▼
Transcribed Text
   │
   ▼
Primary LLM
```

The frontend preserves the original audio file for playback, while the backend operates exclusively on the generated transcript.

---

## Web Search

Search provider:

```text
DuckDuckGo Search
```

Invoked whenever the agent determines that external or up-to-date information is required.

Typical use cases:

* Weather forecasts
* Agricultural news
* Commodity prices
* Recent events

---

## Frontend

The user interface is implemented as a custom component integrated with Streamlit.

Technologies:

* HTML
* CSS
* JavaScript
* WebRTC

Features:

* Persistent conversations
* File uploads
* Camera capture
* Audio recording
* Avatar selection
* Theme customization

---

## Containerization

The application is fully containerized using Docker Compose.

Services:

```text
app
mongodb
```

Startup command:

```bash
docker compose up --build
```

---

## Project Structure

```text
src/
├── frontend/
│   └── index.html       (Custom HTML/CSS/JS user interface)
├── memory.py            (Conversation history and MongoDB integration)
├── rag.py               (Document processing, vector storage, and multimodal inference)
├── tools.py             (Agent tool definitions)
├── graph.py             (Agent graph, routing, and business logic)
├── llm.py               (Groq model initialization and configuration)
└── app.py               (Streamlit server and backend/frontend orchestration)

chroma_db/               (Persistent vector database storage)

public/
└── uploads/             (User-uploaded files)

mongodb/                 (Docker volume containing MongoDB data)
```

---

## Project Goal

To provide a unified multimodal conversational platform that combines:

* LLM-based conversational AI
* Retrieval-Augmented Generation (RAG)
* Persistent memory
* Web search
* Document processing
* Image analysis
* Audio transcription

within a single integrated application architecture.

## Limitations and Known Constraints

This project was developed for educational and learning purposes. Its primary goal is to serve as an experimentation environment for integrating LLMs, Retrieval-Augmented Generation (RAG), vector databases, persistent memory systems, and multimodal interfaces.

### Project Scope

* This is not a commercial product.
* This system was not designed for production use.
* No guarantees are provided regarding stability, availability, or long-term support.
* The project was created as a learning and experimentation exercise.

### Web Search

Although the agent can perform internet searches, several limitations should be considered:

* It does not perform deep research across multiple sources.
* It does not implement advanced fact-checking or source validation workflows.
* It cannot guarantee the accuracy, reliability, or timeliness of retrieved information.
* Search results may contain outdated, incomplete, or low-quality information.

Any information obtained through external searches should be independently verified.

### Image Processing

The system architecture includes support for image analysis, OCR, and visual understanding.

However, at the current stage of development, the vision model previously used by the application is unavailable or has been deprecated by the inference provider.

As a result:

* Image processing may not function correctly.
* Visual analysis requests may fail.
* Vision-related multimodal capabilities may remain disabled until a compatible replacement model is integrated.

### Memory Persistence and RAG

The application uses MongoDB and ChromaDB to store conversations and semantic knowledge.

However:

* There is no guarantee that every interaction will be stored.
* Not all user-provided content is converted into embeddings.
* Not all information can be retrieved later.
* Some data may fail to be indexed due to limitations in the processing pipeline.

While most relevant interactions are typically stored, persistence should not be considered complete or deterministic.

### Code Quality and Architecture

This project was built primarily for experimentation and learning purposes.

Consequently:

* It does not fully follow established enterprise software architecture standards.
* Some implementation decisions prioritize simplicity and development speed over maintainability.
* Certain parts of the codebase may require future refactoring.
* The current structure may complicate maintenance, scalability, and automated testing.

The codebase should be viewed as a functional prototype rather than a production-ready software engineering reference.


