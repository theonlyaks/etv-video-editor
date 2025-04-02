from setuptools import setup, find_packages

setup(
    name="etv_video_editor",
    version="0.3.11",
    package_dir={"": "src"},  # Add this for src layout
    packages=find_packages(where="src"),  # Modified for src layout
    install_requires=[
        "opencv-python>=4.5.0",
        "numpy>=1.19.0",
        "moviepy==2.1.2",
        "ffmpeg-python",
        "pydub>=0.25.1",
        "pytest",
        "aiohttp",
        "openai==1.59.7",
    ],
    extras_require={
        'dev': [
            'pytest',
        ]
    },
    python_requires=">=3.7",
    author="Your Name",
    author_email="your.email@example.com",
    description="A scalable video editing library with effects support",
    keywords="video, editing, effects, opencv",
    classifiers=[
        "Development Status :: 3 - Alpha",
        "Intended Audience :: Developers",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.7",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
    ],
)