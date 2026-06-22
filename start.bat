@echo off
chcp 65001 >nul
echo ====================================
echo 校园跑腿系统启动脚本
echo ====================================
echo.
echo 正在激活虚拟环境...
call FastAPIProject\.venv\Scripts\activate.bat
echo.
echo 正在启动后端服务...
echo 启动后请访问: http://localhost:8000/docs
echo API文档地址: http://localhost:8000/docs
echo.
echo 按 Ctrl+C 停止服务
echo ====================================
echo.
uvicorn main:app --reload --host 0.0.0.0 --port 8000
