#!/usr/bin/env python3

from setuptools import setup, find_packages

with open("README.md", "r", encoding="utf-8") as fh:
    long_description = fh.read()

setup(
    name="neuroflow-viz",
    version="0.2.0",
    author="Nipun Sujesh",
    author_email="your.email@example.com",
    description="Lightweight dataflow tracer for Python functions",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/Luc0-0/NeuroFlow",
    py_modules=["neuroflow"],
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Developers",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
        "Topic :: Software Development :: Libraries :: Python Modules",
        "Topic :: Scientific/Engineering",
        "Topic :: Software Development :: Debuggers",
    ],
    python_requires=">=3.8",
    install_requires=[],
    extras_require={
        "dev": [
            "pytest>=6.0",
            "pytest-cov",
            "black",
            "flake8",
            "mypy",
        ],
        "viz": [
            "graphviz",
        ],
    },
    keywords="dataflow, tracing, debugging, computational-graph, visualization",
)