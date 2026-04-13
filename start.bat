@echo off
echo Starting Multi-Agent Task Executor...

echo [1/2] Starting Python Agent Engine on port 8000...
start "Agent Engine" cmd /k "python cli.py serve"

timeout /t 3 /nobreak >nul

echo [2/2] Starting Java Gateway on port 8080...
cd java-gateway
start "Java Gateway" cmd /k "mvn spring-boot:run"
cd ..

echo.
echo Both services started!
echo   Agent Engine : http://localhost:8000  (internal)
echo   Java Gateway : http://localhost:8080  (public API)
echo.
echo API Endpoints:
echo   POST http://localhost:8080/api/run
echo   GET  http://localhost:8080/api/memory
echo   GET  http://localhost:8080/api/health
