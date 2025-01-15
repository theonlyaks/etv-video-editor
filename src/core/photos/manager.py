from typing import Dict, List, Optional
import random
from .base import PhotoProvider, Photo

class PhotoManager:
    def __init__(self):
        self.providers: Dict[str, PhotoProvider] = {}
    
    def add_provider(self, name: str, provider: PhotoProvider):
        self.providers[name] = provider
    
    async def search(self, query: str, provider: Optional[str] = None, **kwargs) -> Dict[str, List[Photo]]:
        results = {}
        providers_to_search = [provider] if provider else self.providers.keys()
        
        for prov_name in providers_to_search:
            if prov_name in self.providers:
                results[prov_name] = await self.providers[prov_name].search(query, **kwargs)
        
        return results
    
    async def get_by_id(self, provider: str, id: str) -> Photo:
        if provider not in self.providers:
            raise ValueError(f"Provider {provider} not found")
        return await self.providers[provider].get_by_id(id)
    
    async def get_random_photo(self, 
                             query: str, 
                             provider: Optional[str] = None, 
                             top_k: int = 3,
                             **kwargs) -> Optional[Photo]:
        kwargs['per_page'] = max(kwargs.get('per_page', top_k), top_k)
        results = await self.search(query, provider, **kwargs)
        
        if not results:
            return None
            
        available_providers = list(results.keys())
        if not provider and available_providers:
            provider = random.choice(available_providers)
            
        provider_results = results.get(provider, [])
        if not provider_results:
            return None
            
        top_photos = provider_results[:top_k]
        if not top_photos:
            return None
            
        chosen_photo = random.choice(top_photos)
        return await self.get_by_id(provider, chosen_photo.id)
