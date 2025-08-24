"""
Translation Agent - 智能翻译代理
==============================

一个功能强大的智能中英文翻译工具，专为旅行景点介绍和基础翻译场景而设计。
支持多种大语言模型，提供智能翻译模式选择和专业的旅游内容翻译。
"""

from setuptools import setup, find_packages
import os

# 读取版本号
def get_version():
    """从__init__.py文件中获取版本号"""
    version_file = os.path.join(os.path.dirname(__file__), 'src', 'translation_agent', '__init__.py')
    with open(version_file, 'r', encoding='utf-8') as f:
        for line in f:
            if line.startswith('__version__'):
                return line.split('=')[1].strip().strip('"').strip("'")
    return "1.1.0"

# 读取README文件
def get_long_description():
    """读取README文件作为长描述"""
    readme_file = os.path.join(os.path.dirname(__file__), 'README.md')
    if os.path.exists(readme_file):
        with open(readme_file, 'r', encoding='utf-8') as f:
            return f.read()
    return __doc__

# 读取requirements文件
def get_requirements():
    """读取requirements.txt文件"""
    requirements_file = os.path.join(os.path.dirname(__file__), 'requirements.txt')
    requirements = []
    if os.path.exists(requirements_file):
        with open(requirements_file, 'r', encoding='utf-8') as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith('#'):
                    requirements.append(line)
    return requirements

setup(
    name="translation-agent",
    version=get_version(),
    author="Translation Agent Team",
    author_email="support@translation-agent.com",
    description="智能翻译代理 - 专业的中英文翻译工具",
    long_description=get_long_description(),
    long_description_content_type="text/markdown",
    url="https://github.com/your-org/translation-agent",
    project_urls={
        "Bug Reports": "https://github.com/your-org/translation-agent/issues",
        "Source": "https://github.com/your-org/translation-agent",
        "Documentation": "https://translation-agent.readthedocs.io/",
    },
    package_dir={"": "src"},
    packages=find_packages(where="src"),
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Developers",
        "Intended Audience :: End Users/Desktop",
        "Topic :: Software Development :: Libraries :: Python Modules",
        "Topic :: Text Processing :: Linguistic",
        "Topic :: Scientific/Engineering :: Artificial Intelligence",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.7",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Operating System :: OS Independent",
    ],
    python_requires=">=3.7",
    install_requires=get_requirements(),
    extras_require={
        "dev": [
            "pytest>=6.0",
            "pytest-cov>=2.0",
            "pytest-asyncio>=0.18",
            "black>=22.0",
            "flake8>=4.0",
            "mypy>=0.950",
            "pre-commit>=2.15",
        ],
        "docs": [
            "sphinx>=4.0",
            "sphinx-rtd-theme>=1.0",
            "myst-parser>=0.17",
        ],
        "api": [
            "fastapi>=0.100.0",
            "uvicorn[standard]>=0.20.0",
            "gunicorn>=20.0.0",
        ],
    },
    entry_points={
        "console_scripts": [
            "translation-agent=translation_agent.cli.main:main",
            "translation-api=translation_agent.api.server:main",
        ],
    },
    include_package_data=True,
    package_data={
        "translation_agent": [
            "config/*.yaml",
            "config/*.json",
            "templates/*.txt",
        ],
    },
    zip_safe=False,
    keywords=[
        "translation", "ai", "nlp", "chinese", "english", 
        "travel", "tourism", "qwen", "claude", "api"
    ],
    platforms=["any"],
    license="MIT",
)