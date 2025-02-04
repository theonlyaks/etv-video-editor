from typing import Dict, List, Optional
import random
from .base import FootageProvider, VideoFootage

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
        Search for videos and return a random one from top results.
        
        Args:
            query: Search query
            provider: Specific provider to use (optional)
            top_k: Number of top results to choose from
            **kwargs: Additional search parameters
        
        Returns:
            VideoFootage object or None if no results found
        """
        # Ensure we get enough results to choose from
        kwargs['per_page'] = max(kwargs.get('per_page', top_k), top_k)
        
        # Search for videos
        results = await self.search(query, provider, **kwargs)
        
        if not results:
            return None
            
        # If provider not specified, randomly choose from all providers
        available_providers = list(results.keys())
        if not provider and available_providers:
            provider = random.choice(available_providers)
            
        provider_results = results.get(provider, [])
        if not provider_results:
            return None
            
        # Get top_k results and choose random one
        top_videos = provider_results[:top_k]
        if not top_videos:
            return None
            
        chosen_video = random.choice(top_videos)
        
        # Get full video details using ID
        return await self.get_by_id(provider, chosen_video.id)

    async def get_video(self, query: str, provider: Optional[str] = None, **kwargs) -> Optional[str]:
        """
        Get and download a video from the first available provider.
        
        Args:
            query: Search query
            provider: Specific provider to use (optional)
            **kwargs: Additional search parameters
        
        Returns:
            str: Local path to the downloaded video or None if not found
        """
        providers_to_search = [provider] if provider else list(self.providers.keys())
        
        for prov_name in providers_to_search:
            if prov_name in self.providers:
                video_path = await self.providers[prov_name].get_video(query, **kwargs)
                if video_path:
                    return video_path
        
        return None
