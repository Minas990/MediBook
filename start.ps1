
<#
.SYNOPSIS
  Builds and starts MediBook-23 (MySQL check, WAR build + Tomcat 10 deploy, and all 5 Flask services).

.PARAMETER SkipBuild
  Skip rebuilding webapp/target/medibook.war with Maven.
#>

param(
    [switch]$SkipBuild
)

$ErrorActionPreference = "Stop"

$Root = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $Root

# Configure Java and Tomcat
$env:JAVA_HOME = "C:\Program Files\Java\jdk-25"
$env:CATALINA_HOME = "D:\tools\apache-tomcat-10.1.63"

Write-Host "=== MediBook-23 Startup ===" -ForegroundColor Cyan

# Validate Java
if (-not (Test-Path "$env:JAVA_HOME\bin\java.exe")) {
    throw "Java not found at $env:JAVA_HOME"
}

# Validate Tomcat
$tomcatHome = $env:CATALINA_HOME
$binDir = Join-Path $tomcatHome "bin"
$webappsDir = Join-Path $tomcatHome "webapps"

if (-not (Test-Path (Join-Path $binDir "startup.bat"))) {
    throw "Tomcat startup.bat not found at $binDir"
}

if (-not (Test-Path $webappsDir)) {
    throw "Tomcat webapps directory not found."
}

Write-Host "Java: $env:JAVA_HOME" -ForegroundColor Green
Write-Host "Tomcat: $tomcatHome" -ForegroundColor Green

# Helper: check whether a TCP port is listening
function Test-PortListening {
    param([int]$Port)

    return [bool](Get-NetTCPConnection -LocalPort $Port -State Listen -ErrorAction SilentlyContinue |
        Select-Object -First 1)
}

# 1. Ensure MySQL is reachable
Write-Host "[1/4] Checking MySQL (127.0.0.1:3306)..." -ForegroundColor Yellow

$mysqlReady = Test-NetConnection -ComputerName 127.0.0.1 -Port 3306 -InformationLevel Quiet -WarningAction SilentlyContinue

if (-not $mysqlReady) {
    Write-Host "MySQL not reachable. Starting Docker Compose..." -ForegroundColor Yellow

    docker compose up -d

    if ($LASTEXITCODE -ne 0) {
        throw "Docker Compose failed."
    }

    for ($i = 0; $i -lt 30; $i++) {
        Start-Sleep -Seconds 2

        if (Test-NetConnection -ComputerName 127.0.0.1 -Port 3306 -InformationLevel Quiet -WarningAction SilentlyContinue) {
            $mysqlReady = $true
            break
        }
    }

    if (-not $mysqlReady) {
        throw "MySQL did not become ready on 127.0.0.1:3306."
    }
}

Write-Host "MySQL is running." -ForegroundColor Green

# 2. Build the JSP/Servlet WAR
$warPath = Join-Path $Root "webapp\target\medibook.war"

if (-not $SkipBuild) {
    Write-Host "[2/4] Building webapp/target/medibook.war..." -ForegroundColor Yellow

    mvn -f (Join-Path $Root "webapp\pom.xml") clean package

    if ($LASTEXITCODE -ne 0) {
        throw "Maven build failed."
    }
}
else {
    Write-Host "[2/4] Skipping Maven build (-SkipBuild)." -ForegroundColor Yellow
}

if (-not (Test-Path $warPath)) {
    throw "WAR file not found at $warPath"
}

Write-Host "WAR file is ready." -ForegroundColor Green

# 3. Stop Tomcat, deploy WAR, and restart Tomcat
Write-Host "[3/4] Deploying medibook.war to Tomcat 10..." -ForegroundColor Yellow

$deployedDir = Join-Path $webappsDir "medibook"
$deployedWar = Join-Path $webappsDir "medibook.war"

# Stop Tomcat if port 8080 is already listening
if (Test-PortListening -Port 8080) {
    Write-Host "Stopping running Tomcat..." -ForegroundColor Yellow

    & (Join-Path $binDir "shutdown.bat")

    # Wait up to 30 seconds for Tomcat to stop
    $stopped = $false

    for ($i = 0; $i -lt 30; $i++) {
        Start-Sleep -Seconds 1

        if (-not (Test-PortListening -Port 8080)) {
            $stopped = $true
            break
        }
    }

    if (-not $stopped) {
        throw "Tomcat did not stop within 30 seconds. Deployment cancelled to avoid locked WAR files."
    }

    Write-Host "Tomcat stopped successfully." -ForegroundColor Green
}

# Ensure port 8080 is available
if (Test-PortListening -Port 8080) {
    throw "Port 8080 is still occupied. Cannot deploy."
}

# Remove old deployment
if (Test-Path $deployedDir) {
    Remove-Item -Path $deployedDir -Recurse -Force
}

if (Test-Path $deployedWar) {
    Remove-Item -Path $deployedWar -Force
}

# Copy the new WAR
Copy-Item -Path $warPath -Destination $deployedWar -Force

Write-Host "WAR deployed successfully." -ForegroundColor Green

# Start Tomcat
Write-Host "Starting Tomcat from $tomcatHome..." -ForegroundColor Yellow

& (Join-Path $binDir "startup.bat")

# Wait for Tomcat to start
$started = $false

for ($i = 0; $i -lt 30; $i++) {
    Start-Sleep -Seconds 1

    if (Test-PortListening -Port 8080) {
        $started = $true
        break
    }
}

if (-not $started) {
    throw "Tomcat did not start within 30 seconds. Check $tomcatHome\logs\catalina*.log"
}

Write-Host "Tomcat started successfully!" -ForegroundColor Green
Write-Host "Web app URL: http://localhost:8080/medibook/" -ForegroundColor Cyan

# 4. Start all 5 Flask microservices
Write-Host "[4/4] Starting the 5 Flask microservices (Ctrl+C to stop)..." -ForegroundColor Yellow

$venvPython = Join-Path $Root ".venv\Scripts\python.exe"
$servicesScript = Join-Path $Root "Agents\run_services.py"

if (-not (Test-Path $servicesScript)) {
    throw "Flask services script not found: $servicesScript"
}

if (Test-Path $venvPython) {
    & $venvPython $servicesScript
}
else {
    uv run python $servicesScript
}
