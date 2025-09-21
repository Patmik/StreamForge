from setuptools import setup, find_packages

setup(
    name="etl_common",
    version="0.1.0",
    description="Shared ETL components (common) for data pipelines",
    packages=find_packages(include=["etl.common", "etl.common.*"]),
    install_requires=[
        "pandas",
        "sqlalchemy",
        "dotenv"
    ],
    python_requires='>=3.7',
)
