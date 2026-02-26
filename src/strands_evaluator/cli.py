"""CLI entry point for Strands Evaluator"""
import sys
import argparse
from pathlib import Path
from strands_evaluator.orchestrator import EvaluationOrchestrator

def main():
    parser = argparse.ArgumentParser(description="Strands Evaluator")
    parser.add_argument('--config', '-c', default='evaluation_config.yaml')
    parser.add_argument('--output', '-o', help='Output directory')
    parser.add_argument('--verbose', '-v', action='store_true')
    parser.add_argument('--version', action='version', version='0.1.0')
    
    args = parser.parse_args()
    
    if not Path(args.config).exists():
        print(f"❌ Config file not found: {args.config}")
        sys.exit(1)
    
    try:
        orchestrator = EvaluationOrchestrator(args.config)
        if args.output:
            orchestrator.config.output_dir = args.output
        report = orchestrator.run()
        sys.exit(0)
    except Exception as e:
        print(f"❌ Error: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
