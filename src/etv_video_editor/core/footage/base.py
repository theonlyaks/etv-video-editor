from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import List, Optional, Dict, Any
from ..utils.download import download_asset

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

    async def get_video(self, query: str, **kwargs) -> Optional[str]:
        """
        Search for a video and download it, returning the local path.
        
        Args:
            query: Search query
            **kwargs: Additional search parameters
        
        Returns:
            str: Local path to the downloaded video or None if not found
        """
        videos = await self.search(query, **kwargs)
        if not videos:
            return None
            
        video = videos[0]  # Get first result
        if video and video.url:
            return await download_asset(video.url)
        return None
