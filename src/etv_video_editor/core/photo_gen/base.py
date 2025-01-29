from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import List, Optional, Literal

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
