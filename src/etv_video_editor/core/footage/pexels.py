import aiohttp
from typing import List
from .base import FootageProvider, VideoFootage

class PexelsProvider(FootageProvider):
    def __init__(self, api_key: str):
        self.api_key = api_key
        self.base_url = "https://api.pexels.com/videos"
    
    async def search(self, query: str, **kwargs) -> List[VideoFootage]:
        async with aiohttp.ClientSession(headers={"Authorization": self.api_key}) as session:
            params = {
                "query": query,
                "page": kwargs.get("page", 1),
                "per_page": kwargs.get("per_page", 15),
                "orientation": kwargs.get("orientation"),
                "size": kwargs.get("size"),
                "locale": kwargs.get("locale")
            }
            params = {k: v for k, v in params.items() if v is not None}
            
            async with session.get(f"{self.base_url}/search", params=params) as response:
                data = await response.json()
                return [self._parse_video(video) for video in data.get("videos", [])]
    
    async def get_by_id(self, id: str) -> VideoFootage:
        async with aiohttp.ClientSession(headers={"Authorization": self.api_key}) as session:
            async with session.get(f"{self.base_url}/videos/{id}") as response:
                data = await response.json()
                return self._parse_video(data)
    
    def _parse_video(self, video_data: dict) -> VideoFootage:
        # Get the highest quality video file
        video_files = sorted(video_data["video_files"], key=lambda x: x.get("width", 0), reverse=True)
        video_file = video_files[0] if video_files else None
        
        return VideoFootage(
            id=str(video_data["id"]),
            url=video_file["link"] if video_file else "",
            width=video_file.get("width", 0),
            height=video_file.get("height", 0),
            duration=video_data.get("duration", 0),
            provider="pexels",
            thumbnail_url=video_data.get("image", ""),
            title=video_data.get("title", ""),
            tags=[]  # Pexels doesn't provide tags
        )
