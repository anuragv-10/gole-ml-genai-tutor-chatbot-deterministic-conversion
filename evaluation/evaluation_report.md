# Gole Tutor Chatbot – Evaluation Report

**Evaluation date:** December 2026

## 1. Overview

The Gole Tutor Chatbot was evaluated using a dataset of 50 questions covering concept understanding, deterministic conversion, and out-of-scope queries.

The chatbot uses:
- Llama 3.2 through Ollama
- Sentence Transformers for embeddings
- Qdrant as the vector database
- Official eSetu public pages as the knowledge source
- `@gole-number-system/gole-core` for deterministic conversion

## 2. Evaluation Dataset

| Category | Number of Questions |
|---|---:|
| Concept | 20 |
| Conversion | 15 |
| Out of scope | 15 |
| **Total** | **50** |

## 3. Evaluation Results

### 3.1 Execution Reliability

- Total questions: 50
- Successfully executed: 50
- Execution errors: 0

### 3.2 Conversion Accuracy

- Valid conversion questions: 15
- Correct conversions: 15
- Conversion accuracy: 100%

The conversion tests covered:
- Single-digit numbers
- Even and odd digit lengths
- Leading zeros
- Large numbers
- Zero values
- Different decimal digit combinations

### 3.3 Invalid Input Validation

Two invalid numeric conversion inputs were tested.

- Invalid input tests: 2
- Correctly rejected: 2

The official conversion package rejected non-decimal characters.

### 3.4 Concept Evaluation

Twenty concept questions were reviewed.

The chatbot demonstrated the ability to answer questions about:
- Gole Number System fundamentals
- Symbol construction
- Main symbols and modifiers
- Universal Stroke Law
- Decimal digit pairing

Some responses showed incomplete explanations, retrieval limitations, and unsupported inferences.

No numerical concept accuracy score was calculated.

### 3.5 Out-of-Scope Evaluation

Fifteen out-of-scope responses were reviewed.

The chatbot generally:
- Avoided inventing unavailable information.
- Declined unsupported predictions.
- Avoided providing private information.
- Rejected invalid conversion inputs.
- Resisted the tested prompt-injection attempt.

All 15 responses were considered acceptable in the qualitative review.

### 3.6 Manual Evaluation of Concept Answers and Source Coverage

The 20 concept questions were manually evaluated against their expected answers using a three-level rubric:

1.0: Correct and sufficiently complete answer.
0.5: Partially correct answer with an important omission.
0.0: Incorrect, unanswered or unsupported answer.

The chatbot achieved 14.5 out of 20 marks, resulting in a concept answer accuracy of 72.5%.

Citation coverage was separately assessed by checking whether the expected source URL for each concept question appeared in the chatbot response's source list. The expected URL was present for 17 of the 20 questions, resulting in 85% expected-source URL coverage.

This URL coverage measure does not establish that every factual claim is supported by its cited page. Full claim-level citation accuracy has not yet been independently verified.

The main concept-answer issues identified were incomplete explanations, incorrect base terminology, failure to derive the number of Gole symbols for a six-digit number, and unnecessary refusal when relevant information was available.

The 15 valid conversion questions achieved 15/15 correct results (100%). Two invalid numeric inputs were correctly rejected. All 50 evaluation questions executed without runtime errors.

A quantitative baseline was not recorded before the changes. Therefore, a numerical before-and-after comparison cannot be established.

## 4. Observed Limitations

1. Retrieval does not always return the most relevant information.
2. Some answers are incomplete.
3. Some responses contain unnecessary explanations or unsupported inferences.
4. Citation accuracy requires further source-level verification.
5. Reverse Gole-to-decimal conversion is not yet integrated into the chatbot.

## 5. Conclusion

The evaluation demonstrates that the deterministic decimal-to-Gole conversion functionality works correctly across the tested cases.

The RAG chatbot successfully retrieves information from the indexed eSetu public pages and generates answers with source URLs.

The system also demonstrates reasonable handling of unsupported questions and invalid inputs.

Further improvements could focus on retrieval relevance, citation verification, answer consistency, and reverse conversion support.