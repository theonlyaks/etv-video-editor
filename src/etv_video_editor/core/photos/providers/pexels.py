import aiohttp
from typing import List
from ..base import PhotoProvider, Photo

class PexelsPhotoProvider(PhotoProvider):
    def __init__(self, api_key: str):
        self.api_key = api_key
        self.base_url = "https://api.pexels.com/v1"
        
    async def search(self, query: str, **kwargs) -> List[Photo]:
        async with aiohttp.ClientSession(headers={"Authorization": self.api_key}) as session:
            params = {
                "query": query,
                "page": kwargs.get("page", 1),
                "per_page": kwargs.get("per_page", 15),
                "orientation": kwargs.get("orientation"),
                "size": kwargs.get("size"),
                "color": kwargs.get("color"),
                "locale": kwargs.get("locale")
            }
            params = {k: v for k, v in params.items() if v is not None}
            
            async with session.get(f"{self.base_url}/search", params=params) as response:
                data = await response.json()
                return [self._parse_photo(photo) for photo in data.get("photos", [])]
    
    async def get_by_id(self, id: str) -> Photo:
        async with aiohttp.ClientSession(headers={"Authorization": self.api_key}) as session:
            async with session.get(f"{self.base_url}/photos/{id}") as response:
                data = await response.json()
                return self._parse_photo(data)
    
    def _parse_photo(self, photo_data: dict) -> Photo:
        return Photo(
            id=str(photo_data["id"]),
            url=photo_data["src"]["original"],
            width=photo_data.get("width", 0),
            height=photo_data.get("height", 0),
            provider="pexels",
            thumbnail_url=photo_data["src"].get("medium", ""),
            photographer=photo_data.get("photographer"),
            color=photo_data.get("avg_color"),
            tags=[]
        )
