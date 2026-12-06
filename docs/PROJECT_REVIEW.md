# Project Review Guide — Hyundai Automotive Assistant

## 1. Project summary

The Hyundai Automotive Assistant is an independent, document-grounded question-answering application. A user asks questions against a shared Hyundai ALCAZAR reference and can add private official Hyundai PDF brochures. The application searches both sources and returns source information for shared and private material.

The project uses Retrieval-Augmented Generation (RAG). The shared ALCAZAR passages are a curated reference corpus; other vehicle facts must come from a user's uploaded brochures.

## 2. Problem statement

Vehicle brochures contain detailed information spread across many pages. A customer or reviewer may need to search manually to compare features or find a specification. This project provides a conversational interface to search uploaded brochure content and trace answers back to the source pages.

## 3. Objectives

- Provide a simple sign-up and sign-in experience.
- Allow users to upload and manage PDF brochures.
- Extract text and preserve page information.
- Retrieve semantically relevant passages for a natural-language question.
- Produce answers grounded in retrieved brochure text.
- Show source references so users can verify information.
- Keep each user's document collection separate.

## 4. System modules

### A. Frontend
React and Vite provide the browser interface for authentication, document upload/library management and chat.

### B. Authentication
FastAPI validates credentials, stores bcrypt password hashes and issues signed JWT bearer tokens. Protected endpoints identify the current user from the token.

### C. PDF processing
PyMuPDF extracts selectable text page by page. Text is divided into chunks (approximately 950 characters with 160-character overlap in the current implementation). Each chunk retains its page number.

### D. Embedding generation
The Sentence Transformers model `sentence-transformers/all-MiniLM-L6-v2` converts each chunk into a numerical vector. The vectors are stored with their text and metadata.

### E. Retrieval
The user's question is embedded using the same model. The backend searches the shared ALCAZAR reference and only the signed-in user's indexed chunks, ranks the results and selects the most relevant passages. If embedding-model loading fails, lexical-overlap retrieval keeps the shared and private text searchable.

### F. Answer generation
If `OPENAI_API_KEY` is configured, the retrieved passages are sent to the configured OpenAI model with instructions to answer only from the supplied evidence. If no key is configured, the system returns relevant source passages as an extractive fallback.

### G. Database
SQLAlchemy models store users, documents and chunks. SQLite is the local default; a PostgreSQL connection can be supplied through `DATABASE_URL`.

## 5. End-to-end workflow

1. User registers or logs in.
2. Frontend receives a JWT and uses it for protected API requests.
3. User uploads a PDF brochure.
4. Backend validates the PDF extension and file size.
5. PyMuPDF extracts selectable text and page numbers.
6. Text is chunked and embedded.
7. Chunks and document metadata are stored in the database.
8. User asks a question.
9. Backend embeds the question and ranks that user's chunks by cosine similarity.
10. Relevant passages are sent to the answer generator, or returned directly in fallback mode.
11. Frontend displays the answer and source information.

## 6. Main algorithms and concepts

**Text chunking:** Breaks long pages into smaller overlapping text segments. Overlap helps retain context that might otherwise be split across chunk boundaries.

**Sentence embeddings:** Represent text as numerical vectors so semantically similar questions and passages can be compared.

**Cosine similarity:** Measures the angle-based similarity between normalized vectors. A higher score indicates a closer semantic match in this retrieval implementation.

**Retrieval-Augmented Generation:** Retrieves external document evidence first, then uses that evidence as context for answer generation. This helps keep responses tied to the uploaded source material.

## 7. API summary

| Endpoint | Function |
|---|---|
| `GET /api/health` | Check whether the API is responding |
| `GET /api/knowledge` | Return shared Hyundai reference metadata |
| `POST /api/auth/register` | Register a user |
| `POST /api/auth/login` | Authenticate a user |
| `GET /api/documents` | List the current user's documents |
| `POST /api/documents` | Upload and index a PDF |
| `DELETE /api/documents/{document_id}` | Delete a document owned by the current user |
| `POST /api/chat` | Retrieve brochure passages and answer a question |

Interactive API documentation is available at `/docs` while the backend is running.

## 8. Demonstration plan

1. Start the backend and frontend.
2. Register a test account and sign in.
3. Upload an official, text-based Hyundai brochure.
4. Wait for the document to reach the ready status.
5. Ask a question whose answer is explicitly present in the brochure.
6. Show the answer and its filename/page source.
7. Ask a question not covered by the brochure and show that the system reports insufficient supporting information.
8. If the OpenAI key is configured, demonstrate the generated answer; otherwise explain the extractive fallback.

Use actual brochure PDFs and real outputs during the demonstration. Do not invent vehicle specifications or claim that untested flows have passed.

## 9. Current limitations

- Scanned/image-only PDF pages are not OCR-processed.
- First-time embedding use downloads the model and may take time or require more memory.
- The current implementation uses a simple cosine-similarity retrieval pipeline.
- The optional OpenAI mode requires a valid API key and network access.
- The live frontend and backend are deployed on Railway; manual browser acceptance and a complete automated end-to-end regression suite are still outstanding.
- The shared built-in Hyundai reference currently covers selected ALCAZAR details only.
- Original uploaded PDFs are stored on a 500 MB Railway persistent volume mounted at the backend upload directory. PostgreSQL stores extracted chunks and document metadata separately.
- A production system should add regular database backups, rate limiting, monitoring, robust automated tests and operational security controls. The current 500 MB file volume may need expansion or migration to object storage.

## 10. Future scope

- Add OCR for scanned brochures.
- Add structured vehicle and variant metadata extraction.
- Support filters for model, year, trim and document version.
- Add comparison views with evidence for every compared field.
- Add automated backend tests and end-to-end browser tests.
- Add automated backups, document lifecycle management and larger object storage when upload volume requires it.
- Add retrieval evaluation using a curated set of questions and expected source passages.

## 11. Common viva questions

**Q1. What is RAG?**  
RAG means Retrieval-Augmented Generation. The application first retrieves relevant information from documents and then uses that information as context to answer a question.

**Q2. Why use embeddings?**  
Embeddings convert text into vectors. They help retrieve passages based on meaning rather than requiring exact keyword matches.

**Q3. What is cosine similarity?**  
It is a measure of similarity between two vectors based on the cosine of the angle between them. In this project it is used to rank brochure chunks against the user's question.

**Q4. Why split a PDF into chunks?**  
A full brochure can be too large to retrieve or pass as one context. Smaller overlapping chunks make retrieval more focused while retaining nearby context.

**Q5. Why preserve page numbers?**  
Page numbers let users trace an answer back to the original brochure and verify it.

**Q6. What happens if the brochure does not contain the answer?**  
If no passages pass the retrieval threshold, the application says it cannot find supporting information in the shared reference or the user's uploaded brochures.

**Q7. What is the role of FastAPI?**  
FastAPI provides the backend HTTP endpoints for authentication, document management and chat.

**Q8. How are user documents separated?**  
The authenticated user ID is applied when listing documents and retrieving private chunks. Shared Hyundai reference passages are common to all users and do not expose another user's documents.

**Q9. What is the fallback if the OpenAI API key is missing?**  
The application returns relevant retrieved passages directly instead of generating a synthesized response.

**Q10. What are the current limitations?**  
OCR for scanned PDFs is not implemented, the embedding model must be downloaded on first use, and production deployment/operations still need completion.

## 12. Closing statement

The project demonstrates how PDF processing, semantic retrieval, authentication and optional language-model generation can be combined to create a source-grounded automotive information assistant. Its key design principle is to show supporting brochure evidence and avoid inventing vehicle facts.
