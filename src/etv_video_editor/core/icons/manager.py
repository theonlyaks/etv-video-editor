from typing import Dict, List, Optional
from .providers.base import IconProvider, Icon
import random
import asyncio
import os

class IconManager:
    def __init__(self):
        self.providers: Dict[str, IconProvider] = {}
        
    def add_provider(self, name: str, provider: IconProvider):
        self.providers[name] = provider
        
    async def search_icons(self, query: str, provider: str, count: int = 10) -> List[Icon]:
        if provider not in self.providers:
            raise ValueError(f"Provider {provider} not found")
        return await self.providers[provider].search_icons(query=query, count=count)
        
    async def download_icon(self, icon: Icon, provider: str) -> str:
        if provider not in self.providers:
            raise ValueError(f"Provider {provider} not found")
        return await self.providers[provider].download_icon(icon)
        
    async def get_icon(self, query: str, provider: str = "iconfinder", size: int = 512, filepath: str = None) -> Optional[str]:
        """
        One-step helper to search and download an icon
        Args:
            query: Search term for the icon
            provider: Provider name (default: "iconfinder")
            size: Icon size in pixels (default: 512)
            filepath: Optional full path for downloaded file. If None, generates automatic name.
        Returns:
            Downloaded icon path or None if not found
        """
        try:
            icons = await self.search_icons(query=query, provider=provider, count=5)
            if not icons:
                return None
                
            # Randomly select one icon from results
            icon = random.choice(icons)
            print(f"Randomly selected icon ID: {icon.id} from {len(icons)} results")
            
            # Use provided filepath if given, otherwise generate filename
            filename = os.path.basename(filepath) if filepath else f"{query}_icon_{icon.id}.png"
            download_dir = os.path.dirname(filepath) if filepath else "downloads"
            
            return await self.providers[provider].download_icon(
                icon_id=icon.id,
                size=size,
                format="png",
                filename=filename
            )
        except Exception as e:
            print(f"Error getting icon: {str(e)}")
            return None