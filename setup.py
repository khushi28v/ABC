from setuptools import setup, find_packages

setup(
    name="creatorkit",
    version="0.1.0",
    packages=find_packages(),
    include_package_data=True,
    install_requires=[
        "click>=8.1.7",
        "pydantic>=2.5.0",
        "rich>=13.7.0",
        "loguru>=0.7.2",
        "python-dotenv>=1.0.0",
    ],
    entry_points={
        "console_scripts": [
            "creatorkit=creatorkit.cli.main:cli",
        ],
    },
    python_requires=">=3.8",
)
