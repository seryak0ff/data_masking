"""Setup script для обратной совместимости."""

from setuptools import setup, find_packages

setup(
    name="data-masking-core",
    version="0.1.0",
    description="Professional data masking library with reversible synthetic data generation",
    packages=find_packages(),
    install_requires=[
        "cryptography>=41.0.0",
        "faker>=19.0.0",
    ],
    python_requires=">=3.9",
)

