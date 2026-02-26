"""
Strands Evaluator - Production-grade evaluation for Strands SDK multi-agent swarms
"""

from setuptools import setup, find_packages
from pathlib import Path

# Read README
this_directory = Path(__file__).parent
long_description = (this_directory / "README.md").read_text()

setup(
    name="agent-swarm-strands-evaluator",
    version="0.1.0",
    author="Muthaheera Yasmeena",
    author_email="muthaheera@example.com",
    description="Production-grade evaluation framework for Strands SDK multi-agent swarms",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/muthaheera/agent-swarm-strands-evaluator",
    packages=find_packages(where="src"),
    package_dir={"": "src"},
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Developers",
        "Topic :: Software Development :: Testing",
        "Topic :: Scientific/Engineering :: Artificial Intelligence",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
    ],
    python_requires=">=3.10",
    install_requires=[
        "strands-sdk>=0.1.0",
        "strands-evals>=0.1.0",
        "pyyaml>=6.0.0",
        "anthropic>=0.18.0",
        "rich>=13.7.0",
    ],
    extras_require={
        "dev": [
            "pytest>=7.4.0",
            "black>=23.0.0",
            "mypy>=1.0.0",
        ],
    },
    entry_points={
        "console_scripts": [
            "strands-eval=strands_evaluator.cli:main",
        ],
    },
)
