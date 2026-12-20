
import json
import subprocess
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
CLI_PATH = PROJECT_ROOT / "conversion" / "gole_cli.js"


def convert_to_gole(number):
    return run_conversion(str(number), "toGole")


def convert_from_gole(gole_number):
    return run_conversion(str(gole_number), "fromGole")


def run_conversion(value, operation):

    if not CLI_PATH.exists():
        raise FileNotFoundError(
            f"Gole CLI not found: {CLI_PATH}"
        )

    result = subprocess.run(
        [
            "node",
            str(CLI_PATH),
            value,
            operation
        ],
        capture_output=True,
        text=True,
        encoding="utf-8"
    )

    if result.returncode != 0:
        raise ValueError(result.stderr.strip())

    try:
        return json.loads(result.stdout)
    except json.JSONDecodeError as error:
        raise RuntimeError(
            "Invalid JSON returned by Gole CLI."
        ) from error


if __name__ == "__main__":

    test_number = "123456"

    print("Testing decimal to Gole:")
    print(convert_to_gole(test_number))

    print("\nTesting Gole to decimal:")
    print(convert_from_gole("123456"))
