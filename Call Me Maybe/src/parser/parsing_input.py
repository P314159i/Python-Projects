


prompts: list[Prompt] = []

for item in prompt_data:
    prompts.append(Prompt.model_validate(item))