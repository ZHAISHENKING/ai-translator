#!/bin/bash

# Python翻译智能体快速安装脚本

echo "🌍 Python翻译智能体 - 快速安装脚本"
echo "======================================="

# 检查Python版本
echo "检查Python环境..."
python_version=$(python3 --version 2>&1 | grep -o '[0-9]\+\.[0-9]\+')
if [[ -z "$python_version" ]]; then
    echo "❌ 未找到Python3，请先安装Python 3.6+"
    exit 1
fi

echo "✓ 找到Python版本: $python_version"

# 检查pip
if ! command -v pip3 &> /dev/null; then
    echo "❌ 未找到pip3，请先安装pip"
    exit 1
fi

echo "✓ pip3 已安装"

# 安装依赖
echo ""
echo "安装Python依赖包..."
pip3 install -r requirements.txt

if [ $? -eq 0 ]; then
    echo "✓ 依赖包安装成功"
else
    echo "❌ 依赖包安装失败"
    exit 1
fi

# 复制配置文件
echo ""
echo "设置配置文件..."
if [ ! -f ".env" ]; then
    cp .env.example .env
    echo "✓ 已创建配置文件 .env"
else
    echo "✓ 配置文件 .env 已存在"
fi

# 运行配置向导
echo ""
echo "启动配置向导..."
python3 setup.py

echo ""
echo "🎉 安装完成！"
echo ""
echo "快速开始："
echo "  python3 main.py translate \"Hello, world!\""
echo "  python3 main.py interactive"
echo "  python3 main.py info"
echo ""
echo "详细使用方法请参考 README.md"