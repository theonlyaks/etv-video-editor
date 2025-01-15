from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import List, Optional, Dict, Any

@dataclass
class VideoFootage:
    id: str
    url: str
    width: int
    height: int
    duration: float
    provider: str
    thumbnail_url: str
    title: Optional[str] = None
    description: Optional[str] = None
    tags: List[str] = None

class FootageProvider(ABC):
    @abstractmethod
    async def search(self, query: str, **kwargs) -> List[VideoFootage]:
        pass
    
    @abstractmethod
    async def get_by_id(self, id: str) -> VideoFootage:
        pass
