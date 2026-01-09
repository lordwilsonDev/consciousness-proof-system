#!/bin/bash

# Navigate to project directory
cd /Users/lordwilson/consciousness-proof-system

# Initialize git repository
git init

# Add all files
git add .

# Create initial commit
git commit -m "Initial commit: Ultimate Consciousness Proof System - 30K+ lines, 12 proof layers, built in 2 hours"

# Rename branch to main
git branch -M main

# Add remote origin
git remote add origin https://github.com/lordwilsonDev/consciousness-proof-system.git

# Push to GitHub
git push -u origin main

echo "Successfully pushed to GitHub!"
