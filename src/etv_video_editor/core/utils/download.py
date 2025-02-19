import os
import aiohttp
import asyncio
from pathlib import Path
from urllib.parse import urlparse
import sys
import uuid
import base64
import logging

logger = logging.getLogger(__name__)

async def download_asset(url: str, 
                        download_dir: str = "downloads", 
                        filename: str = None,
                        headers: dict = None,
                        is_url: bool = True) -> str:
    """
    Downloads an asset from a URL or saves base64 data.
    
    Args:
        url: URL to download from or base64 data string
        download_dir: Directory to save the file
        filename: Optional custom filename
        headers: Optional request headers
        is_url: If True, treat as URL; if False, treat as base64 data
    
    Returns:
        str: Path to the saved file
    """
    os.makedirs(download_dir, exist_ok=True)

    try:
        if is_url and not url.startswith('data:'):
            # Handle URL download
            async with aiohttp.ClientSession() as session:
                async with session.get(url, headers=headers) as response:
                    if response.status == 200:
                        content = await response.read()
                        content_type = response.headers.get('content-type', '')
                        ext = {
                            "image/jpeg": ".jpg",
                            "image/png": ".png",
                            "video/mp4": ".mp4"
                        }.get(content_type, "")
                        
                        if not ext:
                            ext = os.path.splitext(filename or urlparse(url).path)[1] or '.jpg'
                    else:
                        raise Exception(f"Failed to download asset: {response.status}")
        else:
            # Handle base64 data
            try:
                if url.startswith('data:'):
                    # Extract content type and base64 data from data URL
                    header, base64_data = url.split(',', 1)
                    content_type = header.split(';')[0].split(':')[1]
                    ext = {
                        "image/jpeg": ".jpg",
                        "image/png": ".png"
                    }.get(content_type, ".jpg")
                else:
                    base64_data = url
                    ext = ".jpg"  # Default extension for base64 data
                
                content = base64.b64decode(base64_data)
                logger.debug("Successfully decoded base64 data")
            except Exception as e:
                logger.error(f"Base64 decoding error: {str(e)}")
                raise

        # Generate filename if not provided
        if not filename:
            filename = f"generated_{uuid.uuid4().hex[:8]}{ext}"
        
        filepath = os.path.join(download_dir, filename)
        
        # Save file
        with open(filepath, 'wb') as f:
            f.write(content)
            
        logger.debug(f"Asset saved to: {filepath}")
        return filepath

    except Exception as e:
        logger.error(f"Error in download_asset: {str(e)}")
        if 'response' in locals():
            logger.error(f"Response status: {response.status}")
            logger.error(f"Response headers: {response.headers}")
        return None

async def download_asset_preserve(url: str, headers: dict = None, download_dir: str = "downloads") -> str:
    """
    Downloads an asset from a URL while preserving original filename.
    Returns the local path to the downloaded file.
    """
    os.makedirs(download_dir, exist_ok=True)
    
    # Get exact filename from URL without modifications
    filename = os.path.basename(urlparse(url).path)
    if not filename:
        filename = 'download'
    
    local_path = os.path.join(download_dir, filename)
    print(f"\nDownloading: {filename}")
    
    try:
        async with aiohttp.ClientSession() as session:
            async with session.get(url, headers=headers) as response:
                if response.status == 200:
                    total_size = int(response.headers.get('content-length', 0))
                    block_size = 8192
                    downloaded = 0
                    
                    with open(local_path, 'wb') as f:
                        while True:
                            chunk = await response.content.read(block_size)
                            if not chunk:
                                break
                            f.write(chunk)
                            downloaded += len(chunk)
                            
                            # Show progress only if content length is known
                            if total_size > 0:
                                progress = int((downloaded / total_size) * 100)
                                sys.stdout.write(f"\rProgress: [{('=' * (progress // 2)).ljust(50)}] {progress}%")
                                sys.stdout.flush()
                    
                    print(f"\nDownload completed: {filename}")
                    return local_path
                else:
                    error_text = await response.text()
                    raise Exception(f"Failed to download asset: {response.status}\n{error_text}")
    except Exception as e:
        logger.error(f"Error downloading {url}: {str(e)}")
        return None
