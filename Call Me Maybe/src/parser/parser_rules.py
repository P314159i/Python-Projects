from pydantic import BaseModel, Field, ValidationError


class Prompt(BaseModel):
    prompt: str

class FunctionDefinition(BaseModel):
    name: str
    description: str
    parameters: dict[str, dict["type", str]]
    returns: dict["type", str]
    