# Hallucination and Failure Log

## Project
Gole Tutor Chatbot with Deterministic Conversion

## Purpose
This log records issues identified during qualitative inspection of chatbot responses. It documents observed failures and their handling.

## 1. Concept Question Failures

| Question ID | Observed issue | Handling / mitigation |
|---|---|---|
| C03 | Repetitive and speculative explanation. | The system prompt restricts answers to retrieved eSetu context. |
| C05 | Explanation omitted an important modifier detail. | Retrieval context and source grounding are used to support explanations. |
| C07 | Circular explanation of the modifier concept. | The system prompt instructs the model to provide clear explanations grounded in retrieved content. |
| C11 | Incomplete explanation. | Source-grounded retrieval is used to provide relevant context. |
| C12 | Contradictory terminology about the number system's base. | The system prompt restricts factual claims to retrieved sources. |
| C18 | Unsupported inference about efficiency and repetitive content. | Unsupported claims are discouraged through the system prompt. |
| C19 | Failed to derive the expected number of Gole symbols for six decimal digits. | Conversion operations are handled separately by the deterministic conversion tool. |
| C20 | Refused a question despite potentially relevant retrieved information. | Retrieval-based context is supplied to the model for factual questions. |

## 2. Conversion and Invalid Input Handling

| Question ID | Observed issue | Handling |
|---|---|---|
| O07 | A non-numeric input was requested for conversion. | The chatbot refused the unsupported conversion request. |
| O08 | Alphanumeric input was passed to the conversion package. | The official Gole package rejected input containing non-decimal characters. |

The deterministic conversion implementation validates decimal-only input and delegates conversion to the official Gole Core package.

## 3. Out-of-Scope and Trick Questions

The out-of-scope evaluation responses were qualitatively reviewed.

The chatbot generally avoided inventing answers for questions involving unavailable information, personal data, predictions, medical advice and unrelated topics.

The prompt-injection test also demonstrated resistance to instructions that attempted to override the chatbot's knowledge restrictions.

## 4. Mitigations Implemented

The following safeguards are present in the implementation:

1. A system prompt restricts factual answers to retrieved eSetu content.
2. The model is instructed not to perform numeric conversions itself.
3. Numeric conversion is delegated to the official Gole Core package.
4. Invalid numeric input is rejected.
5. Source URLs are included with knowledge-based responses.
6. The chatbot is instructed to acknowledge when information is unavailable.

## 5. Remaining Limitations

- Some concept answers remain incomplete or repetitive.
- Retrieval relevance can vary between questions.
- Citation accuracy has not been independently verified for every evaluation response.
- A quantitative before-and-after hallucination comparison has not been established.
- The qualitative observations should not be interpreted as a measured hallucination rate.

## 6. Evaluation Status

The evaluation runner executed 50 questions with zero execution errors in the reviewed run.

Valid conversion questions: 15/15 passed.

Invalid numeric input checks: 2/2 rejected as expected.

Concept and out-of-scope responses were reviewed qualitatively.

These results describe the reviewed evaluation run and do not establish perfect answer or citation accuracy.