import os
import aiohttp
import asyncio
from pathlib import Path
from urllib.parse import urlparse
import sys

async def download_asset(url: str, headers: dict = None, download_dir: str = "downloads", filename: str = None) -> str:
    """
    Downloads an asset from a URL and saves it to the specified directory.
    Returns the local path to the downloaded file.
    """
    # Create downloads directory if it doesn't exist
    os.makedirs(download_dir, exist_ok=True)
    
    # Generate filename if not provided
    if not filename:
        filename = os.path.basename(urlparse(url).path)
        if not filename:
            filename = f"asset_{hash(url)}"
    
    # Ensure filename has an extension
    if not os.path.splitext(filename)[1]:
        # Default to .mp4 for videos, .jpg for images
        if any(ext in url.lower() for ext in ['.mp4', '.mov', '.avi']):
            filename += '.mp4'
        else:
            filename += '.jpg'
    
    local_path = os.path.join(download_dir, filename)
    
    # Skip if file already exists
    if os.path.exists(local_path):
        print(f"File already exists: {filename}")
        return local_path
    
    print(f"\nDownloading: {filename}")
    
    # Download the file with progress tracking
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
                        
                        # Calculate and show progress
                        if total_size > 0:
                            progress = int((downloaded / total_size) * 100)
                            sys.stdout.write(f"\rProgress: [{('=' * (progress // 2)).ljust(50)}] {progress}%")
                            sys.stdout.flush()
                
                print(f"\nDownload completed: {filename}")
                return local_path
            else:
                raise Exception(f"Failed to download asset: {response.status}")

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
                        
                        if total_size > 0:
                            progress = int((downloaded / total_size) * 100)
                            sys.stdout.write(f"\rProgress: [{('=' * (progress // 2)).ljust(50)}] {progress}%")
                            sys.stdout.flush()
                
                print(f"\nDownload completed: {filename}")
                return local_path
            else:
                error_text = await response.text()
                raise Exception(f"Failed to download asset: {response.status}\n{error_text}")
