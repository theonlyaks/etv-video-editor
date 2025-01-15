from setuptools import setup, find_packages

setup(
    name="etv-video-editor",
    version="0.1.0",
    packages=find_packages(),
    install_requires=[
        "opencv-python>=4.5.0",
        "numpy>=1.19.0",
        "pydub>=0.25.1",
        "moviepy>=1.0.3",
    ],
    author="Your Name",
    author_email="your.email@example.com",
    description="A scalable video editing library with effects support",
    keywords="video, editing, effects, opencv",
    python_requires=">=3.7",
)
