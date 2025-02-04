from abc import ABC, abstractmethod
from typing import List, Optional, Dict, Any
from dataclasses import dataclass

@dataclass
class Icon:
    id: str
    url: str  # Direct URL to the icon

@dataclass
class IconDetails:
    id: str
    vector_sizes: List[Dict[str, Any]]
    raster_sizes: List[Dict[str, Any]]
    is_premium: bool
    tags: List[str]

class IconProvider(ABC):
    @abstractmethod
    async def search_icons(
        self,
        query: str,
        count: int = 10
    ) -> List[Icon]:
        """Search for icons with given parameters"""
        pass

    @abstractmethod
    async def get_icon_details(self, icon_id: str) -> Optional[IconDetails]:
        """Get detailed information about a specific icon"""
        pass

    @abstractmethod
    async def download_icon(self, icon_id: str, size: int = None, format: str = "png", filename: str = None) -> str:
        """Download icon with specified size and format"""
        pass
