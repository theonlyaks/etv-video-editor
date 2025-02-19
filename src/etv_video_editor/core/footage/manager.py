from typing import Dict, List, Optional
import random
import logging
from .base import FootageProvider, VideoFootage
from ..utils.download import download_asset

class FootageManager:
    def __init__(self):
        self.providers: Dict[str, FootageProvider] = {}
    
    def add_provider(self, name: str, provider: FootageProvider):
        self.providers[name] = provider
    
    async def search(self, query: str, provider: Optional[str] = None, **kwargs) -> Dict[str, List[VideoFootage]]:
        results = {}
        providers_to_search = [provider] if provider else self.providers.keys()
        
        for prov_name in providers_to_search:
            if prov_name in self.providers:
                results[prov_name] = await self.providers[prov_name].search(query, **kwargs)
        
        return results
    
    async def get_by_id(self, provider: str, id: str) -> VideoFootage:
        if provider not in self.providers:
            raise ValueError(f"Provider {provider} not found")
        return await self.providers[provider].get_by_id(id)
    
    async def get_random_video(self, 
                             query: str, 
                             provider: Optional[str] = None, 
                             top_k: int = 3,
                             **kwargs) -> Optional[VideoFootage]:
        """
        Search for videos and return the first result (previously random).
        """
        # Search for videos
        results = await self.search(query, provider, **kwargs)
        
        if not results:
            return None
            
        # If provider not specified, use first provider
        available_providers = list(results.keys())
        if not provider and available_providers:
            provider = available_providers[0]  # Use first provider instead of random
            # Comment out random selection
            # provider = random.choice(available_providers)
            
        provider_results = results.get(provider, [])
        if not provider_results:
            return None
            
        # Get first video instead of random
        chosen_video = provider_results[0]
        # Comment out random selection
        # top_videos = provider_results[:top_k]
        # if not top_videos:
        #     return None
        # chosen_video = random.choice(top_videos)
        
        # Get full video details using ID
        return await self.get_by_id(provider, chosen_video.id)

    async def get_video(self, 
                       query: str,
                       filepath: Optional[str] = None,
                       provider: Optional[str] = None,
                       download_dir: Optional[str] = None,
                       **kwargs) -> Optional[str]:
        """
        Get and download a video from the first available provider.
        
        Args:
            query: Search query
            filepath: Optional path to save the video
            provider: Specific provider to use (optional)
            download_dir: Directory to download the video (optional)
            **kwargs: Additional search parameters
        
        Returns:
            str: Local path to the downloaded video or None if not found
        """
        try:
            video = await self.get_random_video(query, provider, **kwargs)
            if video and video.url:
                downloaded_path = await download_asset(
                    video.url,
                    download_dir=download_dir,
                    filename=filepath
                )
                logging.info(f"Downloaded video to: {downloaded_path}")
                return downloaded_path
        except Exception as e:
            logging.error(f"Failed to get video: {str(e)}")
        return None
