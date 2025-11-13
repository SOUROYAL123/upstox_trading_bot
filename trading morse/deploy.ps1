# =============================================================================
# PRODUCTION DEPLOYMENT SCRIPT
# =============================================================================

# Start the production trading bot with proper error handling
param(
    [Parameter(Mandatory=$false)]
    [string]$Mode = "paper",
    
    [Parameter(Mandatory=$false)]
    [switch]$Install,
    
    [Parameter(Mandatory=$false)]
    [switch]$Setup,
    
    [Parameter(Mandatory=$false)]
    [switch]$Monitor,
    
    [Parameter(Mandatory=$false)]
    [switch]$Stop
)

Write-Host "🚀 PRODUCTION TRADING BOT DEPLOYMENT" -ForegroundColor Green
Write-Host "====================================" -ForegroundColor Green

# Function to install dependencies
function Install-Dependencies {
    Write-Host "📦 Installing Python dependencies..." -ForegroundColor Yellow
    
    $requirements = @(
        "numpy>=1.21.0",
        "pandas>=1.3.0",
        "scikit-learn>=1.0.0",
        "scipy>=1.7.0",
        "requests>=2.25.0",
        "python-dotenv>=0.19.0",
        "cryptography>=3.4.0",
        "websocket-client>=1.0.0",
        "upstox-python-sdk",
        "sqlite3"
    )
    
    foreach ($package in $requirements) {
        Write-Host "Installing $package..." -ForegroundColor Cyan
        pip install $package
    }
    
    Write-Host "✅ Dependencies installed successfully!" -ForegroundColor Green
}

# Function to setup environment
function Setup-Environment {
    Write-Host "🔧 Setting up production environment..." -ForegroundColor Yellow
    
    # Create directories
    $dirs = @("logs", "data", "backups", "config")
    foreach ($dir in $dirs) {
        if (!(Test-Path $dir)) {
            New-Item -ItemType Directory -Path $dir
            Write-Host "✓ Created directory: $dir" -ForegroundColor Green
        }
    }
    
    # Copy .env template if .env doesn't exist
    if (!(Test-Path ".env") -and (Test-Path ".env.template")) {
        Copy-Item ".env.template" ".env"
        Write-Host "✓ Created .env file from template" -ForegroundColor Green
        Write-Host "⚠️  IMPORTANT: Edit .env file with your API credentials!" -ForegroundColor Red
    }
    
    # Setup log rotation
    Write-Host "✓ Environment setup complete!" -ForegroundColor Green
}

# Function to start trading bot
function Start-TradingBot {
    param([string]$TradingMode)
    
    Write-Host "🤖 Starting Trading Bot in $TradingMode mode..." -ForegroundColor Yellow
    
    # Set environment variable
    $env:TRADING_MODE = $TradingMode
    
    # Validate environment
    if ($TradingMode -eq "live") {
        if (!$env:UPSTOX_API_KEY -or !$env:UPSTOX_ACCESS_TOKEN) {
            Write-Host "❌ LIVE mode requires API credentials!" -ForegroundColor Red
            Write-Host "   Please set UPSTOX_API_KEY and UPSTOX_ACCESS_TOKEN in .env file" -ForegroundColor Red
            return
        }
        
        $confirmation = Read-Host "⚠️  You are about to start LIVE TRADING with real money. Type 'YES' to continue"
        if ($confirmation -ne "YES") {
            Write-Host "❌ Live trading cancelled by user" -ForegroundColor Red
            return
        }
    }
    
    # Start the bot
    Write-Host "🚀 Launching trading bot..." -ForegroundColor Green
    python nse500_live_trading_production.py --mode $TradingMode
}

# Function to monitor trading bot
function Monitor-TradingBot {
    Write-Host "📊 Trading Bot Monitoring Dashboard" -ForegroundColor Green
    Write-Host "===================================" -ForegroundColor Green
    
    # Check if bot is running
    $processes = Get-Process -Name "python" -ErrorAction SilentlyContinue | Where-Object {
        $_.CommandLine -like "*nse500_live_trading_production.py*"
    }
    
    if ($processes) {
        Write-Host "✅ Trading bot is running (PID: $($processes.Id))" -ForegroundColor Green
        
        # Show recent logs
        if (Test-Path "logs/trading.log") {
            Write-Host "`n📋 Recent Log Entries:" -ForegroundColor Yellow
            Get-Content "logs/trading.log" -Tail 10
        }
        
        # Show database info
        if (Test-Path "trading_data.db") {
            Write-Host "`n💾 Database Status: Active" -ForegroundColor Green
        }
        
        # Performance metrics
        Write-Host "`n📈 Performance Metrics:" -ForegroundColor Yellow
        Write-Host "CPU Usage: $(Get-Process -Id $processes.Id | Select-Object -ExpandProperty CPU)%" -ForegroundColor Cyan
        Write-Host "Memory Usage: $([math]::Round($processes.WorkingSet / 1MB, 2)) MB" -ForegroundColor Cyan
        
    } else {
        Write-Host "❌ Trading bot is not running" -ForegroundColor Red
    }
    
    # Health checks
    Write-Host "`n🏥 Health Checks:" -ForegroundColor Yellow
    
    # Check internet connectivity
    if (Test-Connection -ComputerName "8.8.8.8" -Count 1 -Quiet) {
        Write-Host "✅ Internet connection: OK" -ForegroundColor Green
    } else {
        Write-Host "❌ Internet connection: FAILED" -ForegroundColor Red
    }
    
    # Check disk space
    $disk = Get-WmiObject -Class Win32_LogicalDisk | Where-Object {$_.DeviceID -eq "C:"}
    $freeSpaceGB = [math]::Round($disk.FreeSpace / 1GB, 2)
    if ($freeSpaceGB -gt 5) {
        Write-Host "✅ Disk space: $freeSpaceGB GB available" -ForegroundColor Green
    } else {
        Write-Host "⚠️ Disk space: $freeSpaceGB GB available (LOW)" -ForegroundColor Yellow
    }
}

# Function to stop trading bot
function Stop-TradingBot {
    Write-Host "🛑 Stopping trading bot..." -ForegroundColor Yellow
    
    $processes = Get-Process -Name "python" -ErrorAction SilentlyContinue | Where-Object {
        $_.CommandLine -like "*nse500_live_trading_production.py*"
    }
    
    if ($processes) {
        foreach ($process in $processes) {
            Write-Host "Stopping process PID: $($process.Id)" -ForegroundColor Cyan
            Stop-Process -Id $process.Id -Force
        }
        Write-Host "✅ Trading bot stopped" -ForegroundColor Green
    } else {
        Write-Host "⚠️ No trading bot processes found" -ForegroundColor Yellow
    }
}

# Main script logic
try {
    if ($Install) {
        Install-Dependencies
    }
    elseif ($Setup) {
        Setup-Environment
    }
    elseif ($Monitor) {
        Monitor-TradingBot
    }
    elseif ($Stop) {
        Stop-TradingBot
    }
    else {
        # Default: Start trading bot
        if (!(Test-Path ".env")) {
            Write-Host "❌ .env file not found!" -ForegroundColor Red
            Write-Host "   Run with -Setup flag first to initialize environment" -ForegroundColor Yellow
            exit 1
        }
        
        Start-TradingBot -TradingMode $Mode
    }
}
catch {
    Write-Host "❌ Error: $($_.Exception.Message)" -ForegroundColor Red
    exit 1
}

Write-Host "`n🏁 Deployment script completed" -ForegroundColor Green
