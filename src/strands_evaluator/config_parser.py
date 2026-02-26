"""
Configuration Parser for Strands Swarm Evaluator
Supports simplified YAML format
"""

import yaml
from dataclasses import dataclass
from typing import List, Dict, Any, Optional, Union
from pathlib import Path


@dataclass
class EvalConfig:
    """Parsed evaluation configuration"""
    
    # Swarm configuration
    swarm_module: Optional[str] = None
    swarm_class: Optional[str] = None
    swarm_factory: Optional[str] = None
    swarm_init_args: Dict[str, Any] = None
    
    # Test sources
    manual_tests: Optional[str] = None
    generate_count: int = 0
    simulate_count: int = 0
    
    # Evaluators
    use_strands_builtin: bool = False
    use_custom: bool = False
    
    # Custom evaluator config
    custom_model: str = "claude-sonnet-4-20250514"
    custom_dimensions: List[Union[str, Dict[str, float]]] = None
    
    # General settings
    output_dir: str = "evaluation_results"
    pass_threshold: float = 0.85
    
    def __post_init__(self):
        if self.custom_dimensions is None:
            self.custom_dimensions = []
        if self.swarm_init_args is None:
            self.swarm_init_args = {}


def load_config(config_path: str) -> EvalConfig:
    """
    Load and parse evaluation config from YAML
    
    Args:
        config_path: Path to YAML config file
    
    Returns:
        EvalConfig object
    
    Example config:
        tests:
          - manual: test_cases.json
          - generate: 30
          - simulate: 10
        
        evaluators:
          - strands_builtin
          - custom:
              dimensions: [accuracy, helpfulness]
        
        output: results
        pass_threshold: 0.85
    """
    with open(config_path, 'r') as f:
        data = yaml.safe_load(f)
    
    config = EvalConfig()
    
    # Parse swarm configuration
    swarm_config = data.get('swarm', {})
    if swarm_config:
        config.swarm_module = swarm_config.get('module')
        config.swarm_class = swarm_config.get('class')
        config.swarm_factory = swarm_config.get('factory')
        config.swarm_init_args = swarm_config.get('init_args', {})
    
    # Parse test sources
    tests = data.get('tests', [])
    for test in tests:
        if isinstance(test, dict):
            if 'manual' in test:
                config.manual_tests = test['manual']
            elif 'generate' in test:
                config.generate_count = test['generate']
            elif 'simulate' in test:
                config.simulate_count = test['simulate']
        elif isinstance(test, str):
            # Simple string format: assume it's a manual test file
            config.manual_tests = test
    
    # Parse evaluators
    evaluators = data.get('evaluators', [])
    for evaluator in evaluators:
        if evaluator == 'strands_builtin':
            config.use_strands_builtin = True
        elif isinstance(evaluator, dict) and 'custom' in evaluator:
            config.use_custom = True
            custom_config = evaluator['custom']
            
            # Parse model
            if 'model' in custom_config:
                config.custom_model = custom_config['model']
            
            # Parse dimensions (simple list format)
            if 'dimensions' in custom_config:
                config.custom_dimensions = custom_config['dimensions']
    
    # Parse general settings
    config.output_dir = data.get('output', 'evaluation_results')
    config.pass_threshold = data.get('pass_threshold', 0.85)
    
    return config


def validate_config(config: EvalConfig) -> List[str]:
    """
    Validate configuration
    
    Args:
        config: EvalConfig to validate
    
    Returns:
        List of error messages (empty if valid)
    """
    errors = []
    
    # Swarm configuration required
    if not config.swarm_module:
        errors.append("Swarm module required (e.g., swarm: {module: my_swarm, class: MySwarm})")
    
    if not (config.swarm_class or config.swarm_factory):
        errors.append("Either swarm.class or swarm.factory required")
    
    # At least one test source
    if not any([config.manual_tests, config.generate_count, config.simulate_count]):
        errors.append("At least one test source required (manual, generate, or simulate)")
    
    # At least one evaluator
    if not (config.use_strands_builtin or config.use_custom):
        errors.append("At least one evaluator required (strands_builtin or custom)")
    
    # Manual test file exists
    if config.manual_tests and not Path(config.manual_tests).exists():
        errors.append(f"Manual test file not found: {config.manual_tests}")
    
    # Custom dimensions if custom evaluator enabled
    if config.use_custom and not config.custom_dimensions:
        errors.append("Custom evaluator requires 'dimensions' list")
    
    # Valid threshold
    if not (0 <= config.pass_threshold <= 1):
        errors.append("pass_threshold must be between 0 and 1")
    
    return errors


# Example usage
if __name__ == "__main__":
    # Test with example config
    example = """
tests:
  - manual: test_cases.json
  - generate: 20

evaluators:
  - strands_builtin
  - custom:
      dimensions: [accuracy, helpfulness, clarity]

output: my_results
pass_threshold: 0.90
"""
    
    import tempfile
    with tempfile.NamedTemporaryFile(mode='w', suffix='.yaml', delete=False) as f:
        f.write(example)
        config_file = f.name
    
    try:
        config = load_config(config_file)
        errors = validate_config(config)
        
        print("✓ Config loaded successfully!")
        print(f"\nConfiguration:")
        print(f"  Manual tests: {config.manual_tests}")
        print(f"  Generate: {config.generate_count}")
        print(f"  Simulate: {config.simulate_count}")
        print(f"  Strands built-in: {config.use_strands_builtin}")
        print(f"  Custom: {config.use_custom}")
        if config.use_custom:
            print(f"  Custom model: {config.custom_model}")
            print(f"  Dimensions: {config.custom_dimensions}")
        print(f"  Output: {config.output_dir}")
        print(f"  Pass threshold: {config.pass_threshold}")
        
        if errors:
            print(f"\n✗ Validation errors:")
            for error in errors:
                print(f"  - {error}")
        else:
            print(f"\n✓ Config is valid!")
    
    finally:
        import os
        os.unlink(config_file)
