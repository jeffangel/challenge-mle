class PromptRegistry:
    def __init__(self):
        self._prompts: dict[str, dict] = {}

    def register(self, prompt: dict) -> None:
        prompt_id = prompt["id"]
        self._prompts[prompt_id] = prompt

    def get(self, prompt_id: str) -> dict:
        if prompt_id not in self._prompts:
            raise KeyError(f"Prompt no registrado: {prompt_id}")
        return self._prompts[prompt_id]
    
    def has(self, prompt_id: str) -> bool:
        return prompt_id in self._prompts
    
    def list(self) -> list[str]:
        return list(self._prompts.keys())

    def size(self) -> int:
        return len(self._prompts)
