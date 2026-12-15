"""
Smart Irrigation System - Setup Configuration
==============================================

A production-ready setup.py for package installation and distribution.

Installation:
    pip install -e .  (development mode)
    pip install .     (production mode)

Usage after installation:
    from smart_irrigation import IrrigationSystem
    system = IrrigationSystem()
    system.run()
"""

from setuptools import setup, find_packages
from pathlib import Path

# Read the README file for long description
this_directory = Path(__file__).parent
long_description = (this_directory / "README.md").read_text(encoding="utf-8")

# Read requirements
requirements = [
    "pandas>=2.0.0",
    "numpy>=1.24.0",
    "scikit-learn>=1.3.0",
    "joblib>=1.3.0",
    "requests>=2.31.0",
    "flask>=3.0.0",
]

# Development requirements
dev_requirements = [
    "pytest>=7.4.0",
    "pytest-cov>=4.1.0",
    "black>=23.0.0",
    "flake8>=6.0.0",
    "mypy>=1.0.0",
    "pre-commit>=3.0.0",
]

setup(
    # Package metadata
    name="smart-irrigation-system",
    version="1.0.0",
    author="Abdul Hadi Sohail",
    author_email="abdulhadisohail786@gmail.com",
    description="AI-powered smart irrigation system using Machine Learning and real-time weather data",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/yourusername/smart-irrigation-system",
    license="MIT",
    
    # Package configuration
    packages=find_packages(where="src"),
    package_dir={"": "src"} if Path("src").exists() else {},
    py_modules=["main", "train_model", "config", "app"],
    
    # Dependencies
    python_requires=">=3.9",
    install_requires=requirements,
    extras_require={
        "dev": dev_requirements,
        "raspberry-pi": ["RPi.GPIO>=0.7.1", "gpiozero>=2.0"],
    },
    
    # Entry points for CLI commands
    entry_points={
        "console_scripts": [
            "irrigation-train=train_model:train",
            "irrigation-run=main:run_system",
        ],
    },
    
    # Package data
    include_package_data=True,
    package_data={
        "": ["templates/*.html", "static/*.css", "static/*.js"],
    },
    
    # Classifiers for PyPI
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Developers",
        "Intended Audience :: Science/Research",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
        "Programming Language :: Python :: 3.13",
        "Topic :: Scientific/Engineering :: Artificial Intelligence",
        "Topic :: Home Automation",
        "Topic :: Software Development :: Libraries :: Python Modules",
    ],
    
    # Keywords for searchability
    keywords=[
        "machine-learning",
        "irrigation",
        "agriculture",
        "iot",
        "random-forest",
        "weather-api",
        "automation",
        "raspberry-pi",
        "smart-agriculture",
    ],
    
    # Project URLs
    project_urls={
        "Bug Reports": "https://github.com/yourusername/smart-irrigation-system/issues",
        "Source": "https://github.com/yourusername/smart-irrigation-system",
        "Documentation": "https://github.com/yourusername/smart-irrigation-system#readme",
    },
)
