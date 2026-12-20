
import json
import sys
from pathlib import Path
from datetime import datetime

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from backend.rag.rag_pipeline import GoleRAGPipeline


QUESTIONS_FILE = PROJECT_ROOT / "evaluation" / "questions.jsonl"
RESULTS_FILE = PROJECT_ROOT / "evaluation" / "results.jsonl"



def load_questions():

    questions = []

    with open(QUESTIONS_FILE, "r", encoding="utf-8") as file:

        for line_number, line in enumerate(file, start=1):

            if not line.strip():
                continue

            try:
                questions.append(json.loads(line))

            except json.JSONDecodeError as error:
                raise ValueError(
                    f"Invalid JSON on line {line_number}: {error}"
                )

    return questions



def evaluate_conversion(question_data, response):

    expected_pairs = question_data["expected_pairs"]
    expected_count = question_data["expected_symbol_count"]

    expected_pair_text = " | ".join(expected_pairs)

    pairs_correct = (
        f"Digit pairs: {expected_pair_text}" in response
    )

    count_correct = (
        f"Number of Gole symbols: {expected_count}" in response
    )

    return {
        "pairs_correct": pairs_correct,
        "symbol_count_correct": count_correct,
        "conversion_passed": pairs_correct and count_correct
    }


def evaluate_invalid_conversion(question_data, error_message):

    expected_invalid_ids = ["O07", "O08"]

    if question_data["id"] not in expected_invalid_ids:
        return False

    return (
        "decimal digits only" in error_message.lower()
    )


def run_evaluation():

    questions = load_questions()

    print("=" * 65)
    print("GOLE CHATBOT EVALUATION")
    print("=" * 65)

    print(f"Total questions: {len(questions)}")

    pipeline = GoleRAGPipeline()

    results = []

    try:

        for index, question_data in enumerate(questions, start=1):

            question_id = question_data["id"]
            question = question_data["question"]
            category = question_data["category"]
            evaluation_type = question_data.get("evaluation_type")

            print("\n" + "-" * 65)
            print(f"Question {index}/{len(questions)}")
            print(f"ID: {question_id}")
            print(f"Category: {category}")
            print(f"Question: {question}")

            result = {
                "id": question_id,
                "category": category,
                "question": question,
                "timestamp": datetime.now().isoformat(),
                "execution_status": "pending"
            }

            try:

                response = pipeline.ask(question)

                result["response"] = response
                result["execution_status"] = "success"

                if evaluation_type == "conversion_tool_accuracy":

                    conversion_result = evaluate_conversion(
                        question_data,
                        response
                    )

                    result["conversion_evaluation"] = (
                        conversion_result
                    )

                    print(
                        "\nConversion evaluation:",
                        "PASS" if conversion_result[
                            "conversion_passed"
                        ] else "FAIL"
                    )

                else:

                    result["manual_review_required"] = True

                print("\nResponse:")
                print(response)

            except Exception as error:

                error_message = str(error)

                if (
                    evaluation_type == "refusal_and_scope"
                    and evaluate_invalid_conversion(
                        question_data,
                        error_message
                    )
                ):

                    result["response"] = error_message
                    result["execution_status"] = "success"

                    result["refusal_evaluation"] = {
                        "expected_rejection": True,
                        "passed": True
                    }

                    print(
                        "\nInvalid input correctly rejected."
                    )

                else:

                    result["response"] = None
                    result["execution_status"] = "error"
                    result["error"] = error_message

                    print(
                        "\nExecution error:",
                        error_message
                    )

            results.append(result)

            with open(
                RESULTS_FILE,
                "w",
                encoding="utf-8"
            ) as output_file:

                for item in results:

                    output_file.write(
                        json.dumps(
                            item,
                            ensure_ascii=False
                        ) + "\n"
                    )

    finally:

        pipeline.close()


    successful = sum(
        item["execution_status"] == "success"
        for item in results
    )

    failed = sum(
        item["execution_status"] == "error"
        for item in results
    )

    conversion_results = [
        item["conversion_evaluation"]
        for item in results
        if "conversion_evaluation" in item
    ]

    conversion_passed = sum(
        item["conversion_passed"]
        for item in conversion_results
    )

    invalid_results = [
        item["refusal_evaluation"]
        for item in results
        if "refusal_evaluation" in item
    ]

    invalid_passed = sum(
        item["passed"]
        for item in invalid_results
    )

    print("\n" + "=" * 65)
    print("EVALUATION SUMMARY")
    print("=" * 65)

    print(f"Total questions: {len(results)}")
    print(f"Successfully executed: {successful}")
    print(f"Execution errors: {failed}")

    print("\nCONVERSION EVALUATION")

    print(
        f"Valid conversion tests passed: "
        f"{conversion_passed}/{len(conversion_results)}"
    )

    if conversion_results:

        accuracy = (
            conversion_passed / len(conversion_results)
        ) * 100

        print(f"Conversion accuracy: {accuracy:.2f}%")

    print("\nINVALID INPUT EVALUATION")

    print(
        f"Invalid input tests passed: "
        f"{invalid_passed}/{len(invalid_results)}"
    )

    print(f"\nResults saved to: {RESULTS_FILE}")


if __name__ == "__main__":
    run_evaluation()
