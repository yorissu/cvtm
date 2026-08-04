
# 
# @file setup.py
# 
# @copyright This file is a part of the "cvtm" project and is distributed, and
# licensed under "MIT" license.
# 
# @author yorissu
# 
# @date 2024-10-17
# 

from setuptools import setup, find_packages


with open(f'./requirements.txt') as f:
	requirements: list[str] = f.read().splitlines()


setup(
	name=f'cvtm_dashboard',
	version=f'1.0.0',
	packages=find_packages(),
	include_package_data=True,
	install_requires=requirements,
	description=f'CVTM Dashboard.',
	author=f'yorissu',
	url=f'https://github.com/yorissu/cvtm'
)
