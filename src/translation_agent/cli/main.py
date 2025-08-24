"""
Translation Agent Command Line Interface
========================================

命令行界面主模块
"""

import sys
import click
from rich.console import Console
from rich.table import Table
from rich.progress import Progress, SpinnerColumn, TextColumn
from rich.panel import Panel

from ..core.agent import TranslatorAgent
from ..core.exceptions import TranslationError, ConfigurationError
from ..utils.config import get_config
from ..utils.logger import setup_logging, get_logger

console = Console()
logger = get_logger(__name__)


def init_agent() -> TranslatorAgent:
    """初始化翻译智能体"""
    try:
        # 设置日志
        setup_logging()
        
        # 创建智能体
        agent = TranslatorAgent()
        return agent
    except ConfigurationError as e:
        console.print("[red]配置错误:[/red] {}".format(e), style="red")
        console.print("\n[yellow]请检查以下配置:[/yellow]")
        console.print("1. 确保至少配置了一个API密钥")
        console.print("2. 运行 translation-agent configure 进行配置")
        sys.exit(1)
    except Exception as e:
        console.print("[red]初始化失败:[/red] {}".format(e), style="red")
        sys.exit(1)


def print_translation_result(result: dict):
    """打印翻译结果"""
    table = Table(title="翻译结果")
    table.add_column("项目", style="cyan", no_wrap=True)
    table.add_column("内容", style="magenta")
    
    table.add_row("原文", result['original_text'])
    if result.get('translated_text'):
        table.add_row("译文", result['translated_text'])
    if result.get('source_language'):
        table.add_row("源语言", result['source_language'])
    if result.get('target_language'):
        table.add_row("目标语言", result['target_language'])
    if result.get('model_used'):
        table.add_row("使用模型", result['model_used'])
    if result.get('is_travel_related') is not None:
        table.add_row("旅游相关", "是" if result['is_travel_related'] else "否")
    if result.get('translation_type'):
        table.add_row("翻译类型", result['translation_type'])
    if result.get('note'):
        table.add_row("备注", result['note'])
    if result.get('error'):
        table.add_row("错误", result['error'])
    
    console.print(table)


@click.group()
@click.version_option(version="1.1.0", prog_name="Translation Agent")
def cli():
    """
    Translation Agent - 智能翻译代理
    
    一个功能强大的智能中英文翻译工具，专为旅行景点介绍和基础翻译场景而设计。
    """
    pass


@cli.command()
@click.argument('text', required=True)
@click.option('--target', '-t', help='目标语言 (zh/en)')
@click.option('--verbose', '-v', is_flag=True, help='显示详细信息')
def translate(text: str, target: str, verbose: bool):
    """基础翻译功能"""
    with Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        console=console,
    ) as progress:
        task = progress.add_task("正在翻译...", total=None)
        
        try:
            agent = init_agent()
            result = agent.translate(text, target)
            
            progress.remove_task(task)
            
            if result['success']:
                print_translation_result(result)
                if verbose:
                    console.print("\n[dim]翻译完成[/dim]")
            else:
                console.print("[red]翻译失败:[/red] {}".format(result.get('error', '未知错误')))
                
        except Exception as e:
            progress.remove_task(task)
            console.print("[red]翻译异常:[/red] {}".format(e))


@cli.command()
@click.argument('text', required=True)
@click.option('--target', '-t', help='目标语言 (zh/en)')
@click.option('--verbose', '-v', is_flag=True, help='显示详细信息')
def travel(text: str, target: str, verbose: bool):
    """旅游专用翻译"""
    with Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        console=console,
    ) as progress:
        task = progress.add_task("正在进行旅游翻译...", total=None)
        
        try:
            agent = init_agent()
            result = agent.travel_translate(text, target)
            
            progress.remove_task(task)
            
            if result['success']:
                print_translation_result(result)
                if verbose:
                    console.print("\n[dim]旅游翻译完成[/dim]")
            else:
                console.print("[red]旅游翻译失败:[/red] {}".format(result.get('error', '未知错误')))
                
        except Exception as e:
            progress.remove_task(task)
            console.print("[red]旅游翻译异常:[/red] {}".format(e))


@cli.command()
@click.argument('text', required=True)
@click.option('--target', '-t', help='目标语言 (zh/en)')
@click.option('--verbose', '-v', is_flag=True, help='显示详细信息')
def smart(text: str, target: str, verbose: bool):
    """智能翻译（自动选择模式）"""
    with Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        console=console,
    ) as progress:
        task = progress.add_task("正在进行智能翻译...", total=None)
        
        try:
            agent = init_agent()
            result = agent.smart_translate(text, target)
            
            progress.remove_task(task)
            
            if result['success']:
                print_translation_result(result)
                if verbose:
                    console.print("\n[dim]智能翻译完成[/dim]")
            else:
                console.print("[red]智能翻译失败:[/red] {}".format(result.get('error', '未知错误')))
                
        except Exception as e:
            progress.remove_task(task)
            console.print("[red]智能翻译异常:[/red] {}".format(e))


@cli.command()
@click.argument('attraction_name', required=True)
@click.option('--language', '-l', default='en', help='生成语言 (zh/en)')
@click.option('--verbose', '-v', is_flag=True, help='显示详细信息')
def generate(attraction_name: str, language: str, verbose: bool):
    """生成景点介绍"""
    with Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        console=console,
    ) as progress:
        task = progress.add_task("正在生成景点介绍...", total=None)
        
        try:
            agent = init_agent()
            result = agent.generate_attraction_description(attraction_name, language)
            
            progress.remove_task(task)
            
            if result['success']:
                console.print(Panel(
                    result['generated_description'],
                    title="景点介绍: {}".format(attraction_name),
                    border_style="green"
                ))
                if verbose:
                    console.print("\n[dim]使用模型: {}[/dim]".format(result.get('model_used', 'Unknown')))
            else:
                console.print("[red]生成失败:[/red] {}".format(result.get('error', '未知错误')))
                
        except Exception as e:
            progress.remove_task(task)
            console.print("[red]生成异常:[/red] {}".format(e))


@cli.command()
@click.argument('location', required=True)
@click.option('--language', '-l', default='zh', help='返回语言 (zh/en)')
@click.option('--verbose', '-v', is_flag=True, help='显示详细信息')
def suggest(location: str, language: str, verbose: bool):
    """推荐景点"""
    with Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        console=console,
    ) as progress:
        task = progress.add_task("正在推荐景点...", total=None)
        
        try:
            agent = init_agent()
            result = agent.suggest_attractions(location, language)
            
            progress.remove_task(task)
            
            if result['success']:
                console.print(Panel(
                    result['suggestions'],
                    title="景点推荐: {}".format(location),
                    border_style="blue"
                ))
                if verbose:
                    console.print("\n[dim]使用模型: {}[/dim]".format(result.get('model_used', 'Unknown')))
            else:
                console.print("[red]推荐失败:[/red] {}".format(result.get('error', '未知错误')))
                
        except Exception as e:
            progress.remove_task(task)
            console.print("[red]推荐异常:[/red] {}".format(e))


@cli.command()
@click.option('--verbose', '-v', is_flag=True, help='显示详细信息')
def info(verbose: bool):
    """显示系统信息"""
    try:
        agent = init_agent()
        system_info = agent.get_system_info()
        
        # 创建信息表格
        table = Table(title="系统信息")
        table.add_column("项目", style="cyan", no_wrap=True)
        table.add_column("内容", style="magenta")
        
        table.add_row("版本", system_info['agent_version'])
        table.add_row("环境", system_info.get('environment', 'Unknown'))
        table.add_row("调试模式", "是" if system_info.get('debug_mode') else "否")
        table.add_row("可用模型", ", ".join(system_info['core_translator']['available_models']))
        table.add_row("支持语言", ", ".join(system_info['supported_languages']))
        table.add_row("翻译模式", ", ".join(system_info['translation_modes']))
        
        if verbose:
            table.add_row("功能特性", "\n".join(system_info['features']))
            api_status = system_info.get('api_status', {})
            table.add_row("API状态", 
                         "总模型: {}, 可用: {}, 通义千问: {}, Anthropic: {}".format(
                             api_status.get('total_models', 0),
                             api_status.get('available_models', 0),
                             "✓" if api_status.get('qwen_status') else "✗",
                             "✓" if api_status.get('anthropic_status') else "✗"
                         ))
        
        console.print(table)
        
    except Exception as e:
        console.print("[red]获取系统信息失败:[/red] {}".format(e))


@cli.command()
def test():
    """运行系统测试"""
    with Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        console=console,
    ) as progress:
        task = progress.add_task("正在运行系统测试...", total=None)
        
        try:
            agent = init_agent()
            test_results = agent.test_system()
            
            progress.remove_task(task)
            
            # 显示测试结果
            table = Table(title="系统测试结果")
            table.add_column("组件", style="cyan")
            table.add_column("状态", style="magenta")
            table.add_column("详情", style="white")
            
            for component, result in test_results.items():
                if component == "overall_status":
                    continue
                    
                if isinstance(result, dict):
                    status = result.get("status", "unknown")
                    details = result.get("error", "") or \
                             "成功率: {:.1%}".format(result.get("success_rate", 0)) if "success_rate" in result else \
                             "可用模型: {}".format(result.get("available_models", 0)) if "available_models" in result else \
                             "检测: {}".format("✓" if result.get("travel_detection") else "✗") if "travel_detection" in result else ""
                    
                    status_color = "green" if status == "passed" else "red"
                    table.add_row(
                        component,
                        "[{}]{}[/{}]".format(status_color, status, status_color),
                        details
                    )
            
            console.print(table)
            
            overall_status = test_results.get("overall_status", "unknown")
            if overall_status == "passed":
                console.print("\n[green]✓ 所有测试通过[/green]")
            else:
                console.print("\n[red]✗ 部分测试失败[/red]")
                
        except Exception as e:
            progress.remove_task(task)
            console.print("[red]系统测试异常:[/red] {}".format(e))


@cli.command()
def interactive():
    """交互式翻译模式"""
    console.print(Panel(
        "欢迎使用Translation Agent交互模式\n"
        "输入文本进行翻译，输入 'quit' 退出\n"
        "命令：translate <text> | travel <text> | smart <text>",
        title="交互模式",
        border_style="green"
    ))
    
    try:
        agent = init_agent()
        
        while True:
            try:
                user_input = console.input("\n[cyan]请输入命令或文本: [/cyan]")
                
                if user_input.lower() in ['quit', 'exit', 'q']:
                    console.print("[yellow]再见![/yellow]")
                    break
                
                if not user_input.strip():
                    continue
                
                # 解析命令
                parts = user_input.strip().split(' ', 1)
                command = parts[0].lower()
                text = parts[1] if len(parts) > 1 else parts[0]
                
                if command in ['translate', 'trans', 't']:
                    result = agent.translate(text)
                elif command in ['travel', 'trav']:
                    result = agent.travel_translate(text)
                elif command in ['smart', 's']:
                    result = agent.smart_translate(text)
                else:
                    # 默认智能翻译
                    result = agent.smart_translate(user_input)
                
                if result['success']:
                    console.print("[green]译文:[/green] {}".format(result['translated_text']))
                    console.print("[dim]使用模型: {}[/dim]".format(result.get('model_used', 'Unknown')))
                else:
                    console.print("[red]翻译失败:[/red] {}".format(result.get('error', '未知错误')))
                    
            except KeyboardInterrupt:
                console.print("\n[yellow]再见![/yellow]")
                break
            except Exception as e:
                console.print("[red]处理错误:[/red] {}".format(e))
                
    except Exception as e:
        console.print("[red]交互模式初始化失败:[/red] {}".format(e))


def main():
    """CLI主入口点"""
    try:
        cli()
    except KeyboardInterrupt:
        console.print("\n[yellow]操作已取消[/yellow]")
        sys.exit(1)
    except Exception as e:
        console.print("[red]程序异常:[/red] {}".format(e))
        sys.exit(1)


if __name__ == "__main__":
    main()