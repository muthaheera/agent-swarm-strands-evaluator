"""
Manual Test Case Loader
Loads test cases from JSON file
"""

import json
from typing import List, Dict, Any
from dataclasses import dataclass


@dataclass
class TestCase:
    """Test case model"""
    test_id: str
    prompt: str
    expected_agents: List[str] = None
    expected_tools: List[str] = None
    expected_contains: List[str] = None
    expected_excludes: List[str] = None
    source: str = "manual"
    
    def __post_init__(self):
        if self.expected_agents is None:
            self.expected_agents = []
        if self.expected_tools is None:
            self.expected_tools = []
        if self.expected_contains is None:
            self.expected_contains = []
        if self.expected_excludes is None:
            self.expected_excludes = []


def load_manual_tests(filepath: str) -> List[TestCase]:
    """
    Load test cases from JSON file
    
    Args:
        filepath: Path to JSON file
    
    Returns:
        List of TestCase objects
    
    Expected JSON format:
        {
          "test_cases": [
            {
              "test_id": "TEST_001",
              "prompt": "Where is the ISS?",
              "expected_agents": ["coordinator", "iss_tracker"],
              "expected_tools": ["get_iss_location"],
              "expected_contains": ["latitude", "longitude"]
            }
          ]
        }
    """
    with open(filepath, 'r') as f:
        data = json.load(f)
    
    test_cases = []
    
    for tc_data in data.get('test_cases', []):
        test_case = TestCase(
            test_id=tc_data['test_id'],
            prompt=tc_data['prompt'],
            expected_agents=tc_data.get('expected_agents', []),
            expected_tools=tc_data.get('expected_tools', []),
            expected_contains=tc_data.get('expected_contains', []),
            expected_excludes=tc_data.get('expected_excludes', []),
            source='manual'
        )
        test_cases.append(test_case)
    
    return test_cases


# Example test_cases.json format
EXAMPLE_TEST_CASES = """
{
  "test_cases": [
    {
      "test_id": "MANUAL_001",
      "prompt": "Where is the ISS right now?",
      "expected_agents": ["coordinator", "iss_tracker"],
      "expected_tools": ["route_to_iss_tracker", "get_iss_location"],
      "expected_contains": ["latitude", "longitude", "altitude"]
    },
    {
      "test_id": "MANUAL_002",
      "prompt": "When can I see the ISS from New York?",
      "expected_agents": ["coordinator", "iss_tracker"],
      "expected_tools": ["route_to_iss_tracker", "get_iss_passes"],
      "expected_contains": ["New York", "pass", "time"]
    },
    {
      "test_id": "MANUAL_003",
      "prompt": "Who is on the ISS?",
      "expected_agents": ["coordinator", "astronaut_info"],
      "expected_tools": ["route_to_astronaut_info", "get_current_astronauts"],
      "expected_contains": ["astronaut", "crew"]
    },
    {
      "test_id": "MANUAL_004",
      "prompt": "When can I see the ISS from NYC and who is on board?",
      "expected_agents": ["coordinator", "iss_tracker", "astronaut_info"],
      "expected_tools": ["route_to_iss_tracker", "route_to_astronaut_info"],
      "expected_contains": ["New York", "pass", "astronaut", "crew"]
    }
  ]
}
"""


if __name__ == "__main__":
    # Test the loader
    import tempfile
    
    with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
        f.write(EXAMPLE_TEST_CASES)
        test_file = f.name
    
    try:
        test_cases = load_manual_tests(test_file)
        print(f"✓ Loaded {len(test_cases)} test cases\n")
        
        for tc in test_cases:
            print(f"{tc.test_id}: {tc.prompt}")
            print(f"  Expected agents: {tc.expected_agents}")
            print(f"  Expected tools: {tc.expected_tools}")
            print()
    
    finally:
        import os
        os.unlink(test_file)
