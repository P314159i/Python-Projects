import json
import sys
from pathlib import Path

# function_calling_tests.json is input --input (user request prompt)
# function_definitions.json is input --functions_definition (has fnc and requirements and its output)
# function_calling_results.json is output --output (prompt, func name, parameters)

base = Path("/home/pidi/Documents/My github repos/Python-42-school/Call Me Maybe/src")

class Parser:

    def file_path(self) -> None:

        prompts= {}
        function_defs = {}
        output: Path = base / "function_calling_results.json"
        err: list[str] = []

        try:
            prompts = base / sys.argv[sys.argv.index("--input") + 1]
        except (ValueError, IndexError):
            prompts = base / "function_calling_tests.json"

        try:
            function_defs = base / sys.argv[
                sys.argv.index("--functions_definition") + 1
            ]
        except (ValueError, IndexError):
            function_defs = base / "function_definitions.json"

        try:
            output = base / sys.argv[sys.argv.index("--output") + 1]
        except (ValueError, IndexError):
            output = base / "function_calling_results.json"

        return prompts, function_defs

    def opening_file(self, prompts: str, function_defs: str) -> None:

        output: Path = base / "function_calling_results.json"
        err: list[str] = []

        try:
            with open(prompts, "r") as file:
                prompts = json.load(file)
                # print(type(prompts)) returned list
        except FileNotFoundError:
            err.append(f"File {prompts} not found... maybe try a file that exists?")
        except json.JSONDecodeError:
            err.append(f"What's all these in {prompts}? surely not json")

        try:
            with open(function_defs, "r") as file:
                function_defs = json.load(file)
                # print(type(function_defs)) returned list
        except FileNotFoundError:
            err.append(f"File {function_defs} not found... maybe try a file that exists?")
        except json.JSONDecodeError:
            err.append(f"What's all these in {function_defs}? surely not json")

        raise SystemExit(err)


x = Parser()
prompts, function_defs = x.file_path()
x.opening_file(prompts, function_defs)



# Create src/__main__.py so your program runs with python -m src.

# Parse the three optional arguments: --functions_definition, --input, and --output.

# Give them appropriate default file paths.

# Open the two input JSON files and parse them using Python's json module.

# Handle missing files and invalid JSON.