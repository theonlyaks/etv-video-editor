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

    async def get_image(self,
                       prompt: str,
                       provider: str,
                       size: str = "1024x1024",
                       quality: str = "standard",
                       **kwargs) -> Optional[str]:
        """
        Generate and download an AI image using specified provider.
        
        Args:
            prompt: Text prompt for image generation
            provider: Name of the provider to use
            size: Image size (e.g. "1024x1024")
            quality: Image quality
            **kwargs: Additional generation parameters
            
        Returns:
            str: Local path to the downloaded image or None if generation failed
        """
        if provider not in self.generators:
            raise ValueError(f"Provider {provider} not found")
            
        return await self.generators[provider].get_image(
            prompt=prompt,
            size=size,
            quality=quality,
            **kwargs
        )
