from typing import List, Optional, Literal
import httpx
import logging
import base64
from ..base import ImageGenerator, GeneratedImage

logger = logging.getLogger(__name__)

AspectRatioType = Literal["1:1", "16:9", "9:16", "21:9", "9:21", "2:3", "3:2", "4:5", "5:4"]

class StableDiffusionGenerator(ImageGenerator):
    def __init__(self, api_key: str, model: str = "sd3.5-large"):
        self.api_key = api_key
        self.model = model
        self.api_url = "https://api.stability.ai/v2beta/stable-image/generate/sd3"

    async def generate(self,
                      prompt: str,
                      size: str = "1024x1024",
                      quality: str = "standard",
                      n: int = 1,
                      aspect_ratio: Optional[AspectRatioType] = None,
                      **kwargs) -> List[GeneratedImage]:
        try:
            headers = {
                "Authorization": f"Bearer {self.api_key}",
                "Accept": "image/*"
            }

            # Use provided aspect_ratio or calculate from size
            if aspect_ratio is None:
                width, height = map(int, size.split('x'))
                aspect_ratio = "1:1"  # default
                if width > height:
                    aspect_ratio = "16:9" if width/height == 16/9 else "21:9"
                elif height > width:
                    aspect_ratio = "9:16" if width/height == 9/16 else "2:3"

            # Prepare multipart form data
            files = {"none": ("", "")}  # Required empty file with filename and content
            data = {
                "prompt": prompt,
                "model": self.model,
                "aspect_ratio": aspect_ratio,
                "samples": str(n),  # Convert to string for form data
                "output_format": "jpeg",
                **{k: str(v) for k, v in kwargs.items()}  # Convert all values to strings
            }

            logger.debug(f"Making request to Stability AI with data: {data}")
            logger.debug(f"API URL: {self.api_url}")
            logger.debug(f"Headers: {headers}")

            timeout = httpx.Timeout(30.0, connect=20.0)
            async with httpx.AsyncClient(timeout=timeout) as client:
                try:
                    response = await client.post(
                        self.api_url,
                        headers=headers,
                        files=files,
                        data=data
                    )
                    
                    logger.debug(f"Response status: {response.status_code}")
                    logger.debug(f"Response headers: {response.headers}")

                    if response.status_code != 200:
                        error_detail = response.json() if response.headers.get("content-type") == "application/json" else "No error details available"
                        logger.error(f"Stability AI API error ({response.status_code}): {error_detail}")
                        logger.error(f"Request data: {data}")
                        logger.error(f"Response headers: {response.headers}")
                        response.raise_for_status()

                    # Handle direct image response
                    width, height = map(int, size.split('x'))
                    images = []
                    
                    # For single image response
                    if response.headers.get("content-type", "").startswith("image/"):
                        image_data = base64.b64encode(response.content).decode('utf-8')
                        images.append(GeneratedImage(
                            url=f"data:image/jpeg;base64,{image_data}",
                            width=width,
                            height=height,
                            provider="stable_diffusion",
                            prompt=prompt,
                            model=self.model
                        ))

                    return images

                except httpx.TimeoutException as e:
                    logger.error(f"Request timed out: {str(e)}")
                    raise

        except httpx.HTTPStatusError as e:
            logger.error(f"HTTP error occurred: {str(e)}")
            logger.error(f"Response body: {e.response.text if e.response else 'No response body'}")
            raise

        except httpx.RequestError as e:
            logger.error(f"Request error occurred: {str(e)}")
            logger.error(f"Error details: {type(e).__name__}: {str(e)}")
            raise

        except Exception as e:
            logger.error(f"Unexpected error in StableDiffusionGenerator: {str(e)}")
            logger.error(f"Error type: {type(e).__name__}")
            logger.exception("Full traceback:")
            raise

