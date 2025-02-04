import aiohttp
from typing import List, Optional
from .base import IconProvider, Icon, IconDetails
from ...utils.download import download_asset  # Changed from download_asset_preserve

class IconFinderProvider(IconProvider):
    def __init__(self, api_key: str):
        self.api_key = api_key
        self.base_url = "https://api.iconfinder.com/v4"
        self.headers = {
            "accept": "application/json",
            "Authorization": f"Bearer {api_key}"
        }

    async def search_icons(self, query: str, count: int = 10) -> List[Icon]:  # Fixed syntax here
        params = {
            "query": query,
            "count": min(count, 100),
            "premium": "0",
            "vector": "1",
            "style": "flat",
        }

        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(
                    f"{self.base_url}/icons/search",
                    headers=self.headers,
                    params=params
                ) as response:
                    if response.status != 200:
                        print(f"API Error: {response.status}")
                        return []
                        
                    data = await response.json()
                    icons = []
                    
                    for icon_data in data.get("icons", []):
                        # Get download URL directly from icon data
                        download_url = icon_data.get("vector_sizes", [{}])[0].get("formats", [{}])[0].get("download_url")
                        if not download_url:
                            # Fallback to raster if vector not available
                            sizes = icon_data.get("raster_sizes", [])
                            if sizes:
                                download_url = sizes[-1].get("formats", [{}])[0].get("download_url")
                        
                        if download_url:
                            icons.append(Icon(
                                id=str(icon_data["icon_id"]),
                                url=download_url
                            ))
                    
                    print(f"Found {len(icons)} icons with valid download URLs")
                    return icons
                    
        except Exception as e:
            print(f"Error fetching icons: {str(e)}")
            return []

    async def get_icon_details(self, icon_id: str) -> Optional[IconDetails]:
        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(
                    f"{self.base_url}/icons/{icon_id}",
                    headers=self.headers
                ) as response:
                    if response.status != 200:
                        print(f"API Error: {response.status}")
                        return None

                    data = await response.json()
                    return IconDetails(
                        id=str(data["icon_id"]),
                        vector_sizes=data.get("vector_sizes", []),
                        raster_sizes=data.get("raster_sizes", []),
                        is_premium=data.get("is_premium", False),
                        tags=data.get("tags", [])
                    )
        except Exception as e:
            print(f"Error fetching icon details: {str(e)}")
            return None

    async def download_icon(self, icon_id: str, size: int = None, format: str = "png", filename: str = None) -> str:
        try:
            details = await self.get_icon_details(icon_id)
            if not details:
                raise ValueError(f"Could not get details for icon {icon_id}")

            # Always get largest raster size available
            largest_size = 0
            download_url = None
            
            if details.raster_sizes:
                size_info = max(details.raster_sizes, key=lambda x: x["size"])
                if size_info:
                    format_info = next((f for f in size_info["formats"] 
                                      if f["format"] == format), None)
                    if format_info:
                        download_url = format_info["download_url"]
                        largest_size = size_info["size"]

            print(f"\nFound largest raster size: {largest_size}px")
            
            if not download_url:
                raise ValueError(f"Could not find suitable format for icon {icon_id}")

            print(f"\nSelected download URL: {download_url}")
            print(f"\nSelected headers: {self.headers}")

            return await download_asset(
                download_url,
                headers=self.headers,
                filename=filename  # Pass the filename to download_asset
            )

        except Exception as e:
            print(f"Error in download_icon: {str(e)}")
            raise
