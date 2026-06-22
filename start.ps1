# 校园跑腿系统启动脚本 (PowerShell)
Write-Host "====================================" -ForegroundColor Cyan
Write-Host "    校园跑腿系统启动脚本" -ForegroundColor Cyan
Write-Host "====================================" -ForegroundColor Cyan
Write-Host ""

# 检查虚拟环境是否存在
if (-not (Test-Path ".\FastAPIProject\.venv\Scripts\Activate.ps1")) {
    Write-Host "❌ 错误: 虚拟环境不存在！" -ForegroundColor Red
    Write-Host "请先运行: python -m venv FastAPIProject\.venv" -ForegroundColor Yellow
    pause
    exit 1
}

Write-Host "✓ 正在激活虚拟环境..." -ForegroundColor Green
& ".\FastAPIProject\.venv\Scripts\Activate.ps1"

Write-Host ""
Write-Host "✓ 正在启动后端服务..." -ForegroundColor Green
Write-Host ""
Write-Host "=====================================" -ForegroundColor Yellow
Write-Host "  服务地址: http://localhost:8000" -ForegroundColor Yellow
Write-Host "  API文档: http://localhost:8000/docs" -ForegroundColor Yellow
Write-Host "=====================================" -ForegroundColor Yellow
Write-Host ""
Write-Host "按 Ctrl+C 停止服务" -ForegroundColor Gray
Write-Host ""

# 启动服务
uvicorn main:app --reload --host 0.0.0.0 --port 8000
