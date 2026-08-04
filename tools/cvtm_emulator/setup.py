
# 
# @file setup.py
# 
# @copyright This file is a part of the "cvtm" project and is distributed, and
# licensed under "MIT" license.
# 
# @author yorissu
# 
# @date 2024-11-10
# 

from setuptools import setup, find_packages


with open('./requirements.txt') as f:
	requirements: list[str] = f.read().splitlines()


setup(
	name='cvtm_emulator',
	version='1.0.0',
	packages=find_packages(),
	include_package_data=True,
	install_requires=requirements,
	description='CVTM Emulator.',
	author='yorissu',
	url='https://github.com/yorissu/cvtm'
)
