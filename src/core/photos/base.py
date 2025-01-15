from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import List, Optional

@dataclass
class Photo:
    id: str
    url: str
    width: int
    height: int
    provider: str
    thumbnail_url: str
    title: Optional[str] = None
    description: Optional[str] = None
    tags: List[str] = None
    photographer: Optional[str] = None
    color: Optional[str] = None

class PhotoProvider(ABC):
    @abstractmethod
    async def search(self, query: str, **kwargs) -> List[Photo]:
        pass
    
    @abstractmethod
    async def get_by_id(self, id: str) -> Photo:
        pass
