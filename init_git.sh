#!/bin/bash
# Git initialization script for agent-swarm-strands-evaluator

echo "🚀 Initializing Git repository for agent-swarm-strands-evaluator"
echo "================================================================"

# Initialize git
git init
echo "✓ Initialized git repository"

# Add all files
git add .
echo "✓ Added all files"

# Create initial commit
git commit -m "Initial commit: Agent Swarm Strands Evaluator

- Production-grade evaluation framework for Strands SDK
- Config-driven with custom dimensions
- LLM-as-judge with reasoning
- pip installable package
- CLI tool: strands-eval
"
echo "✓ Created initial commit"

echo ""
echo "================================================================"
echo "📋 Next steps:"
echo ""
echo "1. Create GitHub repository:"
echo "   https://github.com/new"
echo "   Repository name: agent-swarm-strands-evaluator"
echo ""
echo "2. Add remote and push:"
echo "   git remote add origin https://github.com/muthaheera/agent-swarm-strands-evaluator.git"
echo "   git branch -M main"
echo "   git push -u origin main"
echo ""
echo "3. Users can then install with:"
echo "   pip install git+https://github.com/muthaheera/agent-swarm-strands-evaluator.git"
echo ""
echo "================================================================"
