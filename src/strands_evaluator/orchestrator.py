"""
Main Evaluation Orchestrator
Simplified config-driven evaluation framework
"""

import sys
import os
import time
import json
from pathlib import Path
from typing import List, Dict, Any
from datetime import datetime

# Add src to path
sys.path.insert(0, str(Path(__file__).parent))

from config_parser import load_config, validate_config, EvalConfig
from loaders.manual_loader import load_manual_tests, TestCase
from evaluators.custom_judge import CustomLLMJudge
from reporters.html_reporter import HTMLReporter


class EvaluationOrchestrator:
    """
    Main orchestrator for evaluation pipeline
    
    Usage:
        orchestrator = EvaluationOrchestrator(
            config_path="evaluation_config.yaml",
            swarm=my_swarm
        )
        
        report = orchestrator.run()
    """
    
    def __init__(self, config_path: str, swarm=None):
        """
        Initialize orchestrator
        
        Args:
            config_path: Path to YAML config file
            swarm: Optional pre-initialized swarm (if None, loads from config)
        """
        # Load and validate config
        print("="*70)
        print(" STRANDS SWARM EVALUATION")
        print("="*70)
        print(f"\n📋 Loading config: {config_path}")
        
        self.config = load_config(config_path)
        errors = validate_config(self.config)
        
        if errors:
            print("\n❌ Configuration errors:")
            for error in errors:
                print(f"  • {error}")
            sys.exit(1)
        
        print("✓ Config loaded successfully")
        
        # Load swarm
        if swarm is None:
            print(f"\n🚀 Loading swarm from config...")
            self.swarm = self._load_swarm_from_config()
        else:
            self.swarm = swarm
            print(f"\n🚀 Using provided swarm")
        
        # Initialize evaluators
        self.custom_judge = None
        if self.config.use_custom:
            print(f"\n🤖 Initializing custom LLM judge...")
            self.custom_judge = CustomLLMJudge(
                model=self.config.custom_model,
                dimensions=self.config.custom_dimensions
            )
        
        # Create output directory
        Path(self.config.output_dir).mkdir(parents=True, exist_ok=True)
    
    def _load_swarm_from_config(self):
        """
        Dynamically load swarm from config
        
        Returns:
            Initialized swarm instance
        """
        import importlib
        
        try:
            # Import the module
            module = importlib.import_module(self.config.swarm_module)
            print(f"  ✓ Imported module: {self.config.swarm_module}")
            
            # Get class or factory
            if self.config.swarm_class:
                SwarmClass = getattr(module, self.config.swarm_class)
                swarm = SwarmClass(**self.config.swarm_init_args)
                print(f"  ✓ Created {self.config.swarm_class} instance")
            
            elif self.config.swarm_factory:
                factory_func = getattr(module, self.config.swarm_factory)
                swarm = factory_func(**self.config.swarm_init_args)
                print(f"  ✓ Called {self.config.swarm_factory}()")
            
            else:
                raise ValueError("Either class or factory must be specified")
            
            # Verify swarm has query method
            if not hasattr(swarm, 'query') or not callable(getattr(swarm, 'query')):
                raise AttributeError(
                    f"Swarm must have a callable .query() method. "
                    f"Got: {type(swarm)}"
                )
            
            return swarm
        
        except Exception as e:
            print(f"\n❌ Failed to load swarm: {str(e)}")
            print(f"\nMake sure:")
            print(f"  1. Module '{self.config.swarm_module}' exists")
            print(f"  2. Class/factory '{self.config.swarm_class or self.config.swarm_factory}' is defined")
            print(f"  3. Swarm has a .query(str) -> str method")
            sys.exit(1)
    
    def run(self) -> Dict[str, Any]:
        """
        Run complete evaluation pipeline
        
        Returns:
            Evaluation report dictionary
        """
        start_time = time.time()
        
        # Step 1: Load/generate test cases
        test_cases = self._load_all_test_cases()
        
        print(f"\n{'='*70}")
        print(f" RUNNING EVALUATION")
        print(f" Total test cases: {len(test_cases)}")
        print(f"{'='*70}")
        
        # Step 2: Execute and evaluate each test case
        results = []
        for i, test_case in enumerate(test_cases, 1):
            print(f"\n[{i}/{len(test_cases)}] {test_case.test_id}")
            result = self._evaluate_test_case(test_case)
            results.append(result)
        
        # Step 3: Generate report
        duration_s = time.time() - start_time
        report = self._generate_report(results, duration_s)
        
        # Step 4: Save results
        self._save_results(report)
        
        # Step 5: Print summary
        self._print_summary(report)
        
        return report
    
    def _load_all_test_cases(self) -> List[TestCase]:
        """Load test cases from all enabled sources"""
        all_tests = []
        
        # Manual tests
        if self.config.manual_tests:
            print(f"\n📝 Loading manual tests: {self.config.manual_tests}")
            manual = load_manual_tests(self.config.manual_tests)
            all_tests.extend(manual)
            print(f"  ✓ Loaded {len(manual)} manual test cases")
        
        # Generated tests (Strands)
        if self.config.generate_count > 0:
            print(f"\n🤖 Generating {self.config.generate_count} test cases...")
            print("  ⚠ Strands ExperimentGenerator not yet implemented in this demo")
            print("  ⚠ Add your generator integration here")
            # TODO: Integrate Strands ExperimentGenerator
            # generated = generate_with_strands(count=self.config.generate_count)
            # all_tests.extend(generated)
        
        # Simulated tests (Strands)
        if self.config.simulate_count > 0:
            print(f"\n💬 Simulating {self.config.simulate_count} conversations...")
            print("  ⚠ Strands Simulator not yet implemented in this demo")
            print("  ⚠ Add your simulator integration here")
            # TODO: Integrate Strands Simulator
            # simulated = simulate_with_strands(count=self.config.simulate_count)
            # all_tests.extend(simulated)
        
        if not all_tests:
            print("\n❌ No test cases loaded!")
            sys.exit(1)
        
        return all_tests
    
    def _evaluate_test_case(self, test_case: TestCase) -> Dict[str, Any]:
        """Execute and evaluate a single test case"""
        
        print(f"  Query: {test_case.prompt[:60]}...")
        
        # Execute swarm
        exec_start = time.time()
        try:
            # TODO: Add trace capture
            # with self.swarm.telemetry.start_trace() as trace:
            #     response = self.swarm.query(test_case.prompt)
            #     trace_data = trace.get_all_spans()
            
            response = self.swarm.query(test_case.prompt)
            trace_data = None  # Placeholder
            
            exec_time_ms = (time.time() - exec_start) * 1000
            print(f"  ✓ Executed in {exec_time_ms:.0f}ms")
        
        except Exception as e:
            print(f"  ✗ Execution failed: {str(e)}")
            return {
                'test_id': test_case.test_id,
                'passed': False,
                'error': str(e)
            }
        
        # Extract trace metrics (placeholder)
        trace_metrics = {
            'agents': [],  # Would extract from trace_data
            'tools': [],
            'cost': 0.0,
            'latency_ms': exec_time_ms
        }
        
        # Evaluate with Strands built-in (placeholder)
        strands_scores = {}
        if self.config.use_strands_builtin:
            print(f"  🔍 Strands built-in evaluation...")
            # TODO: Integrate Strands built-in evaluators
            # strands_scores = evaluate_with_strands_builtin(...)
            print(f"    ⚠ Strands built-in evaluators not yet integrated")
        
        # Evaluate with custom LLM judge
        custom_scores = {}
        if self.config.use_custom and self.custom_judge:
            print(f"  🤖 Custom LLM judge evaluation...")
            
            custom_result = self.custom_judge.evaluate(
                prompt=test_case.prompt,
                response=response,
                trace_data=trace_metrics,
                expected={
                    'agents': test_case.expected_agents,
                    'tools': test_case.expected_tools,
                    'contains': test_case.expected_contains
                }
            )
            
            # Print dimension scores
            for dim_score in custom_result.dimension_scores:
                print(f"    {dim_score.dimension}: {dim_score.score:.2f}")
            
            custom_scores = {
                'overall': custom_result.overall_score,
                'dimensions': {
                    ds.dimension: {
                        'score': ds.score,
                        'reasoning': ds.reasoning
                    }
                    for ds in custom_result.dimension_scores
                },
                'passed': custom_result.passed
            }
        
        # Combine scores
        if custom_scores:
            overall_score = custom_scores['overall']
            passed = custom_scores['passed']
        else:
            # Just use strands if custom not enabled
            overall_score = 0.0
            passed = False
        
        print(f"  📊 Overall: {overall_score:.2f} {'✓ PASS' if passed else '✗ FAIL'}")
        
        return {
            'test_id': test_case.test_id,
            'source': test_case.source,
            'prompt': test_case.prompt,
            'response': response,
            'execution_time_ms': exec_time_ms,
            'strands_scores': strands_scores,
            'custom_scores': custom_scores,
            'overall_score': overall_score,
            'passed': passed
        }
    
    def _generate_report(
        self, 
        results: List[Dict], 
        duration_s: float
    ) -> Dict[str, Any]:
        """Generate evaluation report"""
        
        total = len(results)
        passed = sum(1 for r in results if r.get('passed', False))
        
        # Calculate averages
        avg_score = sum(r.get('overall_score', 0) for r in results) / total if total > 0 else 0
        avg_latency = sum(r.get('execution_time_ms', 0) for r in results) / total if total > 0 else 0
        
        # Group by source
        by_source = {}
        for r in results:
            source = r.get('source', 'unknown')
            if source not in by_source:
                by_source[source] = []
            by_source[source].append(r)
        
        # Failures
        failures = [
            {
                'test_id': r['test_id'],
                'prompt': r['prompt'],
                'score': r.get('overall_score', 0),
                'error': r.get('error', '')
            }
            for r in results if not r.get('passed', False)
        ]
        
        return {
            'summary': {
                'total': total,
                'passed': passed,
                'failed': total - passed,
                'pass_rate': passed / total if total > 0 else 0,
                'avg_score': avg_score,
                'avg_latency_ms': avg_latency,
                'duration_s': duration_s
            },
            'by_source': by_source,
            'failures': failures,
            'results': results,
            'timestamp': datetime.now().isoformat(),
            'config': {
                'pass_threshold': self.config.pass_threshold,
                'model': self.config.custom_model if self.config.use_custom else None,
                'dimensions': self.config.custom_dimensions if self.config.use_custom else None
            }
        }
    
    def _save_results(self, report: Dict):
        """Save results to disk"""
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        # Save JSON report
        json_path = f"{self.config.output_dir}/report_{timestamp}.json"
        with open(json_path, 'w') as f:
            json.dump(report, f, indent=2, default=str)
        
        print(f"\n💾 JSON report saved: {json_path}")
        
        # Generate HTML report
        html_reporter = HTMLReporter()
        html_path = f"{self.config.output_dir}/report_{timestamp}.html"
        html_reporter.generate_report(
            results=report['results'],
            summary=report['summary'],
            output_path=html_path
        )
        
        print(f"💾 HTML report saved: {html_path}")
    
    def _print_summary(self, report: Dict):
        """Print evaluation summary"""
        
        summary = report['summary']
        
        print(f"\n{'='*70}")
        print(" EVALUATION SUMMARY")
        print(f"{'='*70}")
        print(f"\n📊 Results:")
        print(f"  Total:      {summary['total']}")
        print(f"  Passed:     {summary['passed']} ({summary['pass_rate']*100:.1f}%)")
        print(f"  Failed:     {summary['failed']}")
        print(f"  Avg Score:  {summary['avg_score']:.2f}")
        print(f"  Avg Time:   {summary['avg_latency_ms']:.0f}ms")
        print(f"  Duration:   {summary['duration_s']:.1f}s")
        
        if report['failures']:
            print(f"\n❌ Failures ({len(report['failures'])}):")
            for f in report['failures'][:5]:  # Show first 5
                print(f"  • {f['test_id']}: {f['prompt'][:50]}... (score: {f['score']:.2f})")
        
        print(f"\n{'='*70}")


def main():
    """Main entry point"""
    
    import argparse
    
    parser = argparse.ArgumentParser(description="Strands Swarm Evaluator")
    parser.add_argument(
        '--config',
        default='evaluation_config.yaml',
        help='Path to config file (default: evaluation_config.yaml)'
    )
    
    args = parser.parse_args()
    
    # Check if config exists
    if not Path(args.config).exists():
        print(f"❌ Config file not found: {args.config}")
        print(f"\nCreate a config file with:")
        print("""
swarm:
  module: swarm
  class: SpaceMissionSwarm

tests:
  - manual: test_cases.json

evaluators:
  - custom:
      dimensions: [accuracy, helpfulness]
""")
        sys.exit(1)
    
    # Run evaluation (swarm loaded from config)
    orchestrator = EvaluationOrchestrator(args.config)
    report = orchestrator.run()


if __name__ == "__main__":
    main()
