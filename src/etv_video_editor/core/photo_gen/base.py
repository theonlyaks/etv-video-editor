from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import List, Optional, Literal
from ..utils.download import download_asset

@dataclass
class GeneratedImage:
    url: str
    width: int
    height: int
    provider: str
    prompt: str
    model: str

class ImageGenerator(ABC):
    @abstractmethod
    async def generate(self, 
                      prompt: str,
                      size: str = "1024x1024",
                      quality: str = "standard",
                      n: int = 1,
                      **kwargs) -> List[GeneratedImage]:
        pass

    async def get_image(self, 
                       prompt: str,
                       size: str = "1024x1024",
                       quality: str = "standard",
                       download_dir: Optional[str] = None,
                       is_url: bool = True,  # Added is_url parameter
                       **kwargs) -> Optional[str]:
        """
        Generate and download an AI image, returning the local path.
        
        Args:
            prompt: Text prompt for image generation
            size: Image size (e.g. "1024x1024")
            quality: Image quality
            download_dir: Directory to download the image to
            is_url: If True, download from URL; if False, treat as base64 data
            **kwargs: Additional generation parameters
            
        Returns:
            str: Local path to the downloaded image or None if generation failed
        """
        images = await self.generate(prompt=prompt, size=size, quality=quality, n=1, **kwargs)
        if not images:
            return None
            
        image = images[0]
        if image and image.url:
            return await download_asset(
                image.url,
                download_dir=download_dir,
                is_url=is_url  # Pass through is_url parameter
            )
        return None
