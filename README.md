# Gole Tutor Chatbot with Deterministic Conversion

A Retrieval-Augmented Generation (RAG) chatbot designed to teach learners about the Gole Number System using publicly available resources from eSetu Solutions Pvt. Ltd. The project combines a locally running open language model, semantic retrieval, Qdrant vector storage and deterministic conversion through the official Gole Core JavaScript package.

## 1. Project Overview

The Gole Tutor Chatbot answers questions about the Gole Number System using information retrieved from publicly accessible eSetu pages.

The system combines:

- Retrieval-Augmented Generation (RAG) for knowledge-based questions.
- Sentence Transformers for generating text embeddings.
- Qdrant for vector storage and similarity search.
- Ollama with Llama 3.2 for answer generation.
- The official `@gole-number-system/gole-core` package for deterministic Gole conversion.

The language model is instructed not to perform numerical conversions itself. Conversion requests are routed to a deterministic tool that delegates conversion operations to the official Gole package.

## 2. Architecture

```text
                  User Question
                        |
                        v
                 Question Router
                        |
              +---------+---------+
              |                   |
              v                   v
       Conversion Request    Knowledge Question
              |                   |
              v                   v
        Python Adapter       Sentence Transformer
              |                   |
              v                   v
        JavaScript CLI        Qdrant Search
              |                   |
              v                   v
        Official Gole         Retrieved Context
        Core Package              |
              |                   v
              |               Llama 3.2
              |                   |
              +---------+---------+
                        |
                        v
                   Final Answer
```

## 3. Technology Stack

| Component | Technology |
|---|---|
| Programming languages | Python, JavaScript |
| Language model | Llama 3.2 |
| LLM runtime | Ollama |
| Embedding model | sentence-transformers/all-MiniLM-L6-v2 |
| Vector database | Qdrant |
| Web extraction | Requests, BeautifulSoup, Trafilatura |
| Conversion package | @gole-number-system/gole-core |
| Conversion package version | 1.0.0 |
| Font dependency version | 1.0.2 |
| Testing | Node.js test runner |

## 4. Project Structure

```text
gole-ml-genai-tutor-chatbot/
|
|-- backend/
|   |-- rag/
|   |   |-- ingestion.py
|   |   |-- chunking.py
|   |   |-- embeddings.py
|   |   |-- inspect_data.py
|   |   |-- retrieval.py
|   |   |-- rag_pipeline.py
|   |
|   |-- llm/
|       |-- ollama_client.py
|
|-- conversion/
|   |-- gole_tool.js
|   |-- gole_cli.js
|   |-- gole_cli_adapter.py
|   |-- test/
|       |-- gole_tool.test.js
|
|-- evaluation/
|   |-- questions.jsonl
|   |-- run_evaluation.py
|   |-- evaluation_report.md
|   |-- hallucination_log.md
|
|-- data/
|   |-- raw_documents.jsonl       (generated locally)
|   |-- chunks.jsonl              (generated locally)
|   |-- qdrant_db/                (generated locally)
|
|-- package.json
|-- package-lock.json
|-- requirements.txt
|-- .gitignore
|-- LICENSE
|-- THIRD_PARTY_NOTICES.md
|-- README.md
```

Generated documents, the local Qdrant database and raw evaluation output are excluded from Git using `.gitignore`.

## 5. Knowledge Ingestion Pipeline

The knowledge base is built from publicly accessible pages on:

https://www.esetu.in

The ingestion process:

1. Reads the website sitemap.
2. Checks crawling permissions using robots.txt.
3. Selects relevant public pages.
4. Extracts readable webpage content.
5. Splits extracted content into chunks.
6. Generates embeddings using Sentence Transformers.
7. Stores embeddings and source metadata in Qdrant.

### Measured ingestion results

| Metric | Measured result |
|---|---:|
| Extracted documents | 58 |
| Total extracted words | 35,398 |
| Generated chunks | 364 |
| Embedding dimensions | 384 |
| Vector database | Qdrant |

These measurements describe the completed ingestion run. They may change when the corpus is rebuilt.

Source URLs are retained with retrieved document chunks and included in knowledge-based chatbot responses.

## 6. Deterministic Conversion Tool

The project uses the official Gole Core npm package:

```bash
npm install @gole-number-system/gole-core
```

Package version used: `1.0.0`.

The integration uses the official package functions:

- `toGole()`
- `golePairs()`
- `goleCount()`
- `fromGole()`
- `toGolePUA()`

The package also provides additional functions such as `fromGolePUA()`, `goleLabel()` and `renderGole()`.

### Python integration

No official Python package was listed in the supplied Gole technology integration documentation.

To support Python-based chatbot integration, this project provides a small Python adapter that invokes a JavaScript CLI through `subprocess`.

The JavaScript CLI imports and calls the official Gole Core package. The Python adapter handles input forwarding and JSON responses rather than implementing its own Gole conversion mapping.

The adapter exposes:

- `convert_to_gole()`
- `convert_from_gole()`

The JavaScript CLI supports both `toGole` and `fromGole` operations.

### Conversion example

Input:

```text
123
```

Output:

```text
Decimal input: 123
Digit pairs: 01 | 23
Number of Gole symbols: 2
Prepared Gole representation: 0123
```

The prepared representation is the decimal digit-pair sequence. It should not be confused with rendered Gole glyphs.

### Input validation and testing

The conversion implementation validates decimal input and rejects non-decimal characters.

Test cases include:

- Zero and single-digit values.
- Odd-length numbers.
- Even-length numbers.
- Leading zeros.
- Invalid characters.
- Empty input.
- Reverse conversion.
- Numerical round-trip checks.

The JavaScript conversion implementation is covered by Node.js unit tests.

## 7. Installation and Setup

### Prerequisites

- Python 3.12
- Node.js 20 or later
- npm
- Ollama
- Git

### Step 1: Clone the repository

```bash
git clone https://github.com/anuragv-10/gole-ml-genai-tutor-chatbot-deterministic-conversion.git
cd gole-ml-genai-tutor-chatbot
```

### Step 2: Install JavaScript dependencies

```bash
npm install
```

### Step 3: Create the Python environment

```bash
conda create -n gole-rag python=3.12
conda activate gole-rag
```

### Step 4: Install Python dependencies

```bash
pip install -r requirements.txt
```

### Step 5: Download the language model

```bash
ollama pull llama3.2
```

Ensure the Ollama service is running.

### Step 6: Run the ingestion pipeline

Run the following commands from the project root:

```bash
python backend/rag/ingestion.py
python backend/rag/chunking.py
python backend/rag/embeddings.py
```

### Step 7: Start the chatbot

```bash
python -m backend.rag.rag_pipeline
```

Type `exit` to stop the chatbot.

## 8. Running Tests and Evaluation

### JavaScript conversion tests

```bash
node --test conversion/test/gole_tool.test.js
```

### Run the evaluation

```bash
python evaluation/run_evaluation.py
```

The evaluation runner generates `evaluation/results.jsonl` locally. This generated file is excluded from Git.

The evaluation dataset and report are maintained in the `evaluation/` directory.

## 9. Evaluation Results

The evaluation dataset contains 50 questions.

| Category | Questions |
|---|---:|
| Concept | 20 |
| Conversion | 15 |
| Out of scope | 15 |
| **Total** | **50** |

### Observed results

| Metric | Result |
|---|---:|
| Successful question executions | 50/50 |
| Execution errors | 0 |
| Valid conversion tests passed | 15/15 |
| Conversion accuracy | 100% |
| Invalid numeric inputs rejected | 2/2 |
| Out-of-scope responses accepted in qualitative review | 15/15 |

Conversion accuracy refers specifically to the 15 valid conversion questions in the reviewed evaluation run. It is not an overall chatbot accuracy score.

### Before and After Evaluation

| Evaluation Metric | Before Improvements | After Improvements |
|---|---:|---:|
| Successful question executions | Not measured | 50/50 |
| Execution errors | Not measured | 0 |
| Valid conversion accuracy | Not measured | 15/15 (100%) |
| Invalid numeric input handling | Not measured | 2/2 correctly rejected |
| Concept answer quality | Not measured | Qualitatively reviewed |
| Out-of-scope handling | Not measured | 15/15 qualitatively accepted |
| Citation accuracy | Not measured | Not quantitatively measured |
| Hallucination rate | Not measured | Not quantitatively measured |

**Evaluation note:** A quantitative baseline was not recorded before the improvements, so a numerical before-and-after comparison cannot be reported. The after results represent the evaluated implementation. Concept answer quality and out-of-scope handling were reviewed qualitatively rather than measured using numerical scores. Citation accuracy and hallucination rate were not quantitatively measured.

Observed issues and remaining limitations are documented in `evaluation/hallucination_log.md`.

Detailed evaluation information is available in `evaluation/evaluation_report.md`.


## 10. Known Limitations

1. Retrieval relevance can vary depending on the wording of a question.
2. Some generated concept explanations may be incomplete or repetitive.
3. Citation accuracy requires further source-level verification.
4. Reverse Gole-to-decimal conversion is supported by the JavaScript CLI and Python adapter but is not integrated into the chatbot's current routing.
5. Visual Gole glyph rendering is not currently presented as the chatbot's standard conversion output.
6. A quantitative before-and-after hallucination comparison has not been established.

## 11. Data Sources and Licensing

### Knowledge sources

The knowledge base uses publicly accessible eSetu pages:

https://www.esetu.in

Source URLs are retained with retrieved documents and displayed with chatbot answers.

### Gole packages

The project uses:

- `@gole-number-system/gole-core` version `1.0.0`.
- `@esetu-solutions/gole-number-system-fonts` version `1.0.2`, installed as a package dependency.

The Gole Core package declares an MIT licence for its source code.

The Gole fonts, glyph designs and other Gole materials are governed separately by the Gole Number System Community Licence v1.0.

Official licence:

https://www.esetu.in/gole-number-system/licence

Required attribution:

**Gole Number System™ by eSetu Solutions Pvt. Ltd. – https://esetu.in**

The project includes `THIRD_PARTY_NOTICES.md` for additional licensing information.

The root MIT licence applies to this project's original code and does not override third-party licences.

## 12. Use of AI Assistance

AI assistance was used during development for:

- Implementation guidance.
- Debugging and troubleshooting.
- Code review and documentation preparation.
- Prompt design.
- Evaluation planning and interpretation.

The author reviewed and integrated the implementation and evaluation outputs.

## 13. Project Status

The implementation includes:

- RAG-based knowledge retrieval using public eSetu resources.
- Local language model integration through Ollama.
- Qdrant vector storage and semantic search.
- Deterministic Gole conversion using the official Gole Core package.
- Python-to-JavaScript conversion integration.
- Unit tests and a 50-question evaluation dataset.
- Evaluation and hallucination documentation.
- Third-party licensing notices and attribution.

Known limitations and evaluation gaps are documented transparently in the evaluation reports.