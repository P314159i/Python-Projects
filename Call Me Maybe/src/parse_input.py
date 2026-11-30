import json
import sys
from pathlib import Path


# function_calling_tests.json is input --input (user request prompt)
# function_definitions.json is input --functions_definition (has fnc and requirements and its output)
# function_calling_results.json is output --output (prompt, func name, parameters)


class Parser:
    def __init__(self) -> None:
        self.prompts: Path = ""
        self.function_defs: Path = ""
        self.output: Path = ""

    def input_output(self) -> None:
        try:
            self.prompts = sys.argv[sys.argv.index("--input") + 1]
        except (ValueError, IndexError):
            self.prompts = "/home/mintpi/Desktop/Codam/Call Me Maybe/src/function_calling_tests.json"
        try:
            self.function_defs = sys.argv[sys.argv.index("--functions_definition") + 1]
        except (ValueError, IndexError):
            self.function_defs = "/home/mintpi/Desktop/Codam/Call Me Maybe/src/function_definitions.json"
        try:
            self.output = "/home/mintpi/Desktop/Codam/Call Me Maybe/src" / sys.argv[sys.argv.index("--output") + 1]
        except (ValueError, IndexError):
            self.output = "/home/mintpi/Desktop/Codam/Call Me Maybe/src/function_calling_results.json"


        print(self.prompts)
        # try:
        #     with open(func_defs, "r") as file:
        #         func_defs
        #     with open(function_call, "r") as file:
        #         funcs = json.load(file)
        #         print(type(funcs))
        # except FileNotFoundError:
        #     raise SystemExit("\nFile not found luv... maybe try a file that exists?")
        # except json.JSONDecodeError:
        #     raise SystemExit("\nWhat's all these? surely not json")


x = Parser
x.input_output(x)



# Create src/__main__.py so your program runs with python -m src.

# Parse the three optional arguments: --functions_definition, --input, and --output.

# Give them appropriate default file paths.

# Open the two input JSON files and parse them using Python's json module.

# Handle missing files and invalid JSON.