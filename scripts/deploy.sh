#!/bin/bash
#
# Translation Agent 部署脚本
# 自动化部署到各种环境
#

set -e  # 遇到错误立即退出

# 颜色定义
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# 日志函数
log_info() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

log_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

log_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

log_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# 显示帮助信息
show_help() {
    cat << EOF
Translation Agent 部署脚本

用法: $0 [选项] [环境]

环境:
    dev         开发环境部署
    staging     测试环境部署  
    prod        生产环境部署
    docker      Docker容器部署
    local       本地开发环境

选项:
    -h, --help          显示此帮助信息
    -v, --verbose       详细输出
    -c, --clean         清理部署
    --skip-deps         跳过依赖安装
    --skip-tests        跳过测试
    --port PORT         指定端口 (默认: 8000)
    --workers NUM       工作进程数 (默认: 4)

示例:
    $0 dev                  # 部署到开发环境
    $0 prod --port 8080     # 部署到生产环境，端口8080
    $0 docker --clean       # 清理并重新构建Docker
    $0 local --skip-tests   # 本地部署，跳过测试

EOF
}

# 默认配置
ENVIRONMENT=""
VERBOSE=false
CLEAN=false
SKIP_DEPS=false
SKIP_TESTS=false
PORT=8000
WORKERS=4

# 解析命令行参数
parse_args() {
    while [[ $# -gt 0 ]]; do
        case $1 in
            -h|--help)
                show_help
                exit 0
                ;;
            -v|--verbose)
                VERBOSE=true
                shift
                ;;
            -c|--clean)
                CLEAN=true
                shift
                ;;
            --skip-deps)
                SKIP_DEPS=true
                shift
                ;;
            --skip-tests)
                SKIP_TESTS=true
                shift
                ;;
            --port)
                PORT="$2"
                shift 2
                ;;
            --workers)
                WORKERS="$2"
                shift 2
                ;;
            dev|staging|prod|docker|local)
                ENVIRONMENT="$1"
                shift
                ;;
            *)
                log_error "未知参数: $1"
                show_help
                exit 1
                ;;
        esac
    done

    if [[ -z "$ENVIRONMENT" ]]; then
        log_error "请指定部署环境"
        show_help
        exit 1
    fi
}

# 检查系统要求
check_requirements() {
    log_info "检查系统要求..."
    
    # 检查Python
    if ! command -v python3 &> /dev/null; then
        log_error "Python 3 未安装"
        exit 1
    fi
    
    local python_version=$(python3 --version | cut -d' ' -f2)
    log_info "Python版本: $python_version"
    
    # 检查pip
    if ! command -v pip3 &> /dev/null; then
        log_error "pip3 未安装"
        exit 1
    fi
    
    # 检查Git（用于版本信息）
    if command -v git &> /dev/null; then
        local git_commit=$(git rev-parse --short HEAD 2>/dev/null || echo "unknown")
        log_info "Git提交: $git_commit"
    fi
    
    log_success "系统要求检查通过"
}

# 安装依赖
install_dependencies() {
    if [[ "$SKIP_DEPS" == true ]]; then
        log_warning "跳过依赖安装"
        return
    fi
    
    log_info "安装依赖..."
    
    # 升级pip
    python3 -m pip install --upgrade pip
    
    # 安装项目依赖
    case $ENVIRONMENT in
        dev|local)
            pip3 install -e ".[dev,api]"
            ;;
        staging)
            pip3 install -e ".[test,api]" 
            ;;
        prod)
            pip3 install -e ".[api]"
            ;;
        docker)
            # Docker环境在Dockerfile中处理依赖
            return
            ;;
    esac
    
    log_success "依赖安装完成"
}

# 运行测试
run_tests() {
    if [[ "$SKIP_TESTS" == true ]]; then
        log_warning "跳过测试"
        return
    fi
    
    log_info "运行测试..."
    
    if command -v pytest &> /dev/null; then
        pytest tests/ -v
        log_success "测试通过"
    else
        log_warning "pytest未安装，跳过测试"
    fi
}

# 创建配置文件
setup_config() {
    log_info "设置配置文件..."
    
    # 创建.env文件（如果不存在）
    if [[ ! -f .env ]]; then
        if [[ -f .env.example ]]; then
            cp .env.example .env
            log_info "已创建.env文件，请配置API密钥"
        else
            log_warning ".env.example文件不存在"
        fi
    fi
    
    # 根据环境设置特定配置
    case $ENVIRONMENT in
        dev|local)
            echo "ENVIRONMENT=development" >> .env.local
            echo "DEBUG=true" >> .env.local
            echo "LOG_LEVEL=DEBUG" >> .env.local
            ;;
        staging)
            echo "ENVIRONMENT=staging" >> .env.staging
            echo "DEBUG=false" >> .env.staging
            echo "LOG_LEVEL=INFO" >> .env.staging
            ;;
        prod)
            echo "ENVIRONMENT=production" >> .env.prod
            echo "DEBUG=false" >> .env.prod
            echo "LOG_LEVEL=WARNING" >> .env.prod
            ;;
    esac
    
    log_success "配置文件设置完成"
}

# 清理部署
clean_deployment() {
    if [[ "$CLEAN" == true ]]; then
        log_info "清理部署..."
        
        # 清理Python缓存
        find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
        find . -type f -name "*.pyc" -delete 2>/dev/null || true
        
        # 清理构建文件
        rm -rf build/ dist/ *.egg-info/ 2>/dev/null || true
        
        # 清理日志文件
        rm -rf logs/ 2>/dev/null || true
        
        # 清理测试覆盖率文件
        rm -rf .coverage htmlcov/ .pytest_cache/ 2>/dev/null || true
        
        log_success "清理完成"
    fi
}

# Docker部署
deploy_docker() {
    log_info "Docker部署..."
    
    if ! command -v docker &> /dev/null; then
        log_error "Docker未安装"
        exit 1
    fi
    
    # 构建镜像
    log_info "构建Docker镜像..."
    docker build -t translation-agent:latest .
    
    # 停止现有容器
    docker stop translation-agent 2>/dev/null || true
    docker rm translation-agent 2>/dev/null || true
    
    # 启动新容器
    log_info "启动Docker容器..."
    docker run -d \
        --name translation-agent \
        -p $PORT:8000 \
        --env-file .env \
        translation-agent:latest
    
    log_success "Docker部署完成"
    log_info "API服务: http://localhost:$PORT"
    log_info "API文档: http://localhost:$PORT/docs"
}

# 本地开发部署
deploy_local() {
    log_info "本地开发部署..."
    
    # 启动开发服务器
    log_info "启动开发服务器 (端口: $PORT)..."
    python3 -m translation_agent.api.server \
        --mode dev \
        --host 127.0.0.1 \
        --port $PORT
}

# 生产部署
deploy_production() {
    log_info "生产环境部署..."
    
    # 检查Gunicorn
    if ! pip3 show gunicorn &> /dev/null; then
        log_info "安装Gunicorn..."
        pip3 install gunicorn
    fi
    
    # 启动生产服务器
    log_info "启动生产服务器 (端口: $PORT, 进程: $WORKERS)..."
    python3 -m translation_agent.api.server \
        --mode gunicorn \
        --host 0.0.0.0 \
        --port $PORT \
        --workers $WORKERS
}

# 检查部署状态
check_deployment() {
    log_info "检查部署状态..."
    
    local max_attempts=30
    local attempt=1
    
    while [[ $attempt -le $max_attempts ]]; do
        if curl -s "http://localhost:$PORT/api/v1/health" > /dev/null; then
            log_success "服务已启动并正常运行"
            log_info "API服务: http://localhost:$PORT"
            log_info "API文档: http://localhost:$PORT/docs"
            log_info "健康检查: http://localhost:$PORT/api/v1/health"
            return 0
        fi
        
        log_info "等待服务启动... ($attempt/$max_attempts)"
        sleep 2
        ((attempt++))
    done
    
    log_error "服务启动超时"
    return 1
}

# 主函数
main() {
    log_info "Translation Agent 部署脚本"
    echo "================================"
    
    # 解析参数
    parse_args "$@"
    
    log_info "部署环境: $ENVIRONMENT"
    log_info "端口: $PORT"
    
    # 执行部署步骤
    check_requirements
    clean_deployment
    install_dependencies
    setup_config
    run_tests
    
    # 根据环境执行部署
    case $ENVIRONMENT in
        local|dev)
            deploy_local &
            ;;
        staging|prod)
            deploy_production &
            ;;
        docker)
            deploy_docker
            ;;
    esac
    
    # 检查部署状态（除了Docker）
    if [[ "$ENVIRONMENT" != "docker" ]]; then
        sleep 3  # 给服务一点启动时间
        check_deployment
    fi
    
    log_success "部署完成！"
}

# 脚本入口
if [[ "${BASH_SOURCE[0]}" == "${0}" ]]; then
    main "$@"
fi