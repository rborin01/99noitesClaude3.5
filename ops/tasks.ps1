# PowerShell script for managing the 99 Noites project
param(
    [Parameter(Position=0, Mandatory=$true)]
    [string]$Task
)

# Set error action preference
$ErrorActionPreference = "Stop"

# Define paths
$rootDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$frontendDir = Join-Path $rootDir "..\frontend"
$backendDir = Join-Path $rootDir "..\backend"

# Function to run frontend and backend in parallel
function Start-DevServers {
    # Start backend
    Start-Job -Name "backend" -ScriptBlock {
        param($backendDir)
        Set-Location $backendDir
        & ./venv/Scripts/activate.ps1
        python -m uvicorn app.main:app --reload --port 8000
    } -ArgumentList $backendDir

    # Start frontend
    Start-Job -Name "frontend" -ScriptBlock {
        param($frontendDir)
        Set-Location $frontendDir
        pnpm dev
    } -ArgumentList $frontendDir

    # Display outputs
    Get-Job | Receive-Job -Wait -AutoRemoveJob
}

# Setup task
function Initialize-Project {
    Write-Host "🚀 Setting up the project..."

    # Install pnpm globally if not installed
    if (-not (Get-Command pnpm -ErrorAction SilentlyContinue)) {
        Write-Host "Installing pnpm globally..."
        npm install -g pnpm
    }

    # Frontend setup
    Write-Host "Setting up frontend..."
    Set-Location $frontendDir
    pnpm install

    # Backend setup
    Write-Host "Setting up backend..."
    Set-Location $backendDir
    
    # Create Python virtual environment if it doesn't exist
    if (-not (Test-Path "./venv")) {
        python -m venv venv
    }
    
    # Activate virtual environment and install dependencies
    & ./venv/Scripts/activate.ps1
    python -m pip install -r requirements.txt
    
    Write-Host "✅ Setup completed successfully!"
}

# Build task
function Build-Project {
    Write-Host "🏗️ Building the project..."
    
    # Build frontend
    Set-Location $frontendDir
    pnpm build
    
    Write-Host "✅ Build completed!"
}

# Serve task
function Serve-Project {
    Write-Host "🌐 Serving the built project..."
    
    Set-Location $frontendDir
    pnpm preview
}

# Deploy to GitHub Pages task
function Deploy-ToGitHubPages {
    Write-Host "🚀 Deploying to GitHub Pages..."
    
    # Build the project
    Build-Project
    
    # Create gh-pages branch if it doesn't exist
    git checkout -b gh-pages
    
    # Copy dist folder contents to root
    Copy-Item -Path "$frontendDir\dist\*" -Destination "." -Recurse -Force
    
    # Add and commit changes
    git add .
    git commit -m "Deploy to GitHub Pages"
    
    # Push to gh-pages branch
    git push origin gh-pages --force
    
    # Return to previous branch
    git checkout -
    
    Write-Host "✅ Deployed to GitHub Pages!"
}

# Execute the requested task
switch ($Task) {
    "setup" { Initialize-Project }
    "dev" { Start-DevServers }
    "build" { Build-Project }
    "serve" { Serve-Project }
    "deploy-gh-pages" { Deploy-ToGitHubPages }
    default { Write-Host "❌ Invalid task. Available tasks: setup, dev, build, serve, deploy-gh-pages" }
}