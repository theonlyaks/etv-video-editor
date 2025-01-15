from typing import Dict, List, Optional
from .base import ImageGenerator, GeneratedImage

class GeneratorManager:
    def __init__(self):
        self.generators: Dict[str, ImageGenerator] = {}
    
    def add_generator(self, name: str, generator: ImageGenerator):
        self.generators[name] = generator
    
    async def generate(self,
                      prompt: str,
                      provider: str,
                      size: str = "1024x1024",
                      quality: str = "standard",
                      n: int = 1,
                      **kwargs) -> List[GeneratedImage]:
        if provider not in self.generators:
            raise ValueError(f"Provider {provider} not found")
            
        return await self.generators[provider].generate(
            prompt=prompt,
            size=size,
            quality=quality,
            n=n,
            **kwargs
        )
