from typing import List
from openai import AsyncOpenAI
from ..base import ImageGenerator, GeneratedImage

class DalleGenerator(ImageGenerator):
    def __init__(self, api_key: str, model: str = "dall-e-3"):
        self.client = AsyncOpenAI(api_key=api_key)
        self.model = model
    
    async def generate(self,
                      prompt: str,
                      size: str = "1024x1024",
                      quality: str = "standard",
                      n: int = 1,
                      **kwargs) -> List[GeneratedImage]:
        response = await self.client.images.generate(
            model=self.model,
            prompt=prompt,
            size=size,
            quality=quality,
            n=n,
            **kwargs
        )
        
        images = []
        for image_data in response.data:
            width, height = map(int, size.split('x'))
            images.append(GeneratedImage(
                url=image_data.url,
                width=width,
                height=height,
                provider="dalle",
                prompt=prompt,
                model=self.model
            ))
            
        return images
