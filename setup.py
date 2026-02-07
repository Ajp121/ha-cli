from setuptools import setup, find_packages

setup(
    name='ha-cli',
    version='0.1.0',
    packages=find_packages(),
    include_package_data=True,
    install_requires=[
        'click>=8.1.0',
        'requests>=2.31.0',
    ],
    entry_points={
        'console_scripts': [
            'ha=ha_cli.cli:main',
        ],
    },
    author='Your Name',
    description='A CLI tool for controlling Home Assistant',
    python_requires='>=3.7',
)
