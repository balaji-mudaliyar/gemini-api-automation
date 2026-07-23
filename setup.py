from setuptools import setup, find_packages

requires = [
    "pytest",
    "coverage",
    "requests",
    "python-dotenv",
]

setup(
    name="app",
    packages=find_packages(),
    install_requires=requires,
)
