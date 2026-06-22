@echo off
chcp 65001 >nul
echo ====================================
echo    校园跑腿系统测试工具
echo ====================================
echo.
echo [1] 运行完整测试并生成报告（推荐）
echo [2] 运行快速测试
echo [3] 测试用户注册和登录
echo [4] 退出
echo.
set /p choice=请选择 (1-4): 

if "%choice%"=="1" goto full_test
if "%choice%"=="2" goto quick_test
if "%choice%"=="3" goto auth_test
if "%choice%"=="4" goto end

:full_test
echo.
echo ====================================
echo 正在运行完整测试...
echo ====================================
call FastAPIProject\.venv\Scripts\activate.bat
python test_report_generator.py
echo.
echo 测试完成！报告已生成。
pause
goto end

:quick_test
echo.
echo ====================================
echo 正在运行快速测试...
echo ====================================
call FastAPIProject\.venv\Scripts\activate.bat
python test_complete_system.py
echo.
pause
goto end

:auth_test
echo.
echo ====================================
echo 正在测试用户认证...
echo ====================================
call FastAPIProject\.venv\Scripts\activate.bat
python test_api.py
echo.
pause
goto end

:end
echo.
echo 谢谢使用！
