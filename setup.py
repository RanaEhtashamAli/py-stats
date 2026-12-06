from setuptools import setup, find_packages

with open("README.md", "r", encoding="utf-8") as fh:
    long_description = fh.read()

setup(
    name="python-stats",
    version="2.0.0",
    author="Rana Ehtasham Ali",
    author_email="ranaehtashamali1@gmail.com",
    description="A pure-Python module providing comprehensive statistics functions",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/RanaEhtashamAli/py-stats",
    packages=find_packages(include=["py_stats", "py_stats.*"]),  # not tests/
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Science/Research",
        "Intended Audience :: Education",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
        "Programming Language :: Python :: 3",
            "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
        "Topic :: Scientific/Engineering :: Mathematics",
        "Topic :: Scientific/Engineering :: Information Analysis",
    ],
    python_requires=">=3.8",  # math.prod needs 3.8
    # py_stats is pure Python: it imports only math, numbers and statistics
    # from the standard library. numpy was listed here but never imported,
    # which forced a compiled dependency on every install for nothing.
    # pyproject.toml (the authoritative metadata) already declares none.
    install_requires=[],
    extras_require={
        "dev": [
            "pytest>=6.0",
            "pytest-cov>=2.0",
            "black>=21.0",
            "flake8>=3.8",
            "mypy>=0.900",
            # Verification only; py_stats has no runtime dependencies.
            "numpy>=1.20",
            "scipy>=1.7",
            "hypothesis>=6.0",
        ],
    },
) 