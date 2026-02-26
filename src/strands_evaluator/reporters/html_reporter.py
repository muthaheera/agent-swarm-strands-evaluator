"""
HTML Reporter for Strands Evaluator
Generates comprehensive HTML reports with reasoning
"""

from typing import List, Dict, Any
from datetime import datetime
from pathlib import Path


class HTMLReporter:
    """Generate beautiful HTML evaluation reports"""
    
    def generate_report(
        self,
        results: List[Dict[str, Any]],
        summary: Dict[str, Any],
        output_path: str = None
    ) -> str:
        """
        Generate HTML report from evaluation results
        
        Args:
            results: List of test results
            summary: Summary statistics
            output_path: Path to save HTML file
        
        Returns:
            Path to generated HTML file
        """
        html = self._build_html(results, summary)
        
        # Determine output path
        if output_path is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            output_path = f"evaluation_report_{timestamp}.html"
        
        # Ensure .html extension
        if not output_path.endswith('.html'):
            output_path += '.html'
        
        # Write HTML file
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(html)
        
        return output_path
    
    def _build_html(self, results: List[Dict], summary: Dict) -> str:
        """Build complete HTML report"""
        
        # Build test result cards
        test_cards = self._build_test_cards(results)
        
        html = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Strands Swarm Evaluation Report</title>
    <style>
        * {{
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }}
        
        body {{
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, 'Helvetica Neue', Arial, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            padding: 20px;
            min-height: 100vh;
        }}
        
        .container {{
            max-width: 1200px;
            margin: 0 auto;
            background: white;
            border-radius: 12px;
            box-shadow: 0 20px 60px rgba(0,0,0,0.3);
            overflow: hidden;
        }}
        
        .header {{
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 40px;
            text-align: center;
        }}
        
        .header h1 {{
            font-size: 36px;
            margin-bottom: 10px;
        }}
        
        .header p {{
            opacity: 0.9;
            font-size: 16px;
        }}
        
        .summary {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 20px;
            padding: 40px;
            background: #f8f9fa;
        }}
        
        .stat-card {{
            background: white;
            padding: 25px;
            border-radius: 8px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
            text-align: center;
        }}
        
        .stat-value {{
            font-size: 48px;
            font-weight: bold;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            background-clip: text;
        }}
        
        .stat-label {{
            color: #6c757d;
            margin-top: 10px;
            font-size: 14px;
            text-transform: uppercase;
            letter-spacing: 1px;
        }}
        
        .results-section {{
            padding: 40px;
        }}
        
        .results-section h2 {{
            font-size: 28px;
            margin-bottom: 30px;
            color: #2c3e50;
        }}
        
        .test-card {{
            background: white;
            border: 1px solid #e0e0e0;
            border-radius: 8px;
            margin-bottom: 20px;
            overflow: hidden;
            transition: box-shadow 0.3s;
        }}
        
        .test-card:hover {{
            box-shadow: 0 4px 20px rgba(0,0,0,0.1);
        }}
        
        .test-header {{
            padding: 20px;
            cursor: pointer;
            display: flex;
            justify-content: space-between;
            align-items: center;
            background: #f8f9fa;
        }}
        
        .test-header.pass {{
            border-left: 5px solid #28a745;
        }}
        
        .test-header.fail {{
            border-left: 5px solid #dc3545;
        }}
        
        .test-title {{
            font-weight: 600;
            font-size: 18px;
            color: #2c3e50;
        }}
        
        .test-score {{
            font-size: 24px;
            font-weight: bold;
        }}
        
        .test-score.pass {{
            color: #28a745;
        }}
        
        .test-score.fail {{
            color: #dc3545;
        }}
        
        .test-body {{
            padding: 0;
            max-height: 0;
            overflow: hidden;
            transition: max-height 0.3s ease-out;
        }}
        
        .test-body.show {{
            max-height: 2000px;
            padding: 20px;
        }}
        
        .test-section {{
            margin-bottom: 20px;
        }}
        
        .test-section h4 {{
            color: #667eea;
            margin-bottom: 10px;
            font-size: 16px;
        }}
        
        .dimension-scores {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 15px;
            margin-bottom: 20px;
        }}
        
        .dimension-card {{
            background: #f8f9fa;
            padding: 15px;
            border-radius: 6px;
            border-left: 3px solid #667eea;
        }}
        
        .dimension-name {{
            font-weight: 600;
            color: #2c3e50;
            margin-bottom: 5px;
            text-transform: capitalize;
        }}
        
        .dimension-score {{
            font-size: 32px;
            font-weight: bold;
            color: #667eea;
        }}
        
        .reasoning-box {{
            background: #fff3cd;
            border-left: 4px solid #ffc107;
            padding: 15px;
            border-radius: 4px;
            margin-top: 10px;
            font-size: 14px;
            line-height: 1.6;
            color: #856404;
        }}
        
        .prompt-box {{
            background: #e7f3ff;
            border-left: 4px solid #2196F3;
            padding: 15px;
            border-radius: 4px;
            margin-bottom: 15px;
        }}
        
        .response-box {{
            background: #f0f0f0;
            padding: 15px;
            border-radius: 4px;
            font-family: monospace;
            font-size: 13px;
            line-height: 1.5;
        }}
        
        .footer {{
            background: #2c3e50;
            color: white;
            text-align: center;
            padding: 20px;
            font-size: 14px;
        }}
        
        .badge {{
            display: inline-block;
            padding: 4px 12px;
            border-radius: 12px;
            font-size: 12px;
            font-weight: 600;
            margin-left: 10px;
        }}
        
        .badge.pass {{
            background: #d4edda;
            color: #155724;
        }}
        
        .badge.fail {{
            background: #f8d7da;
            color: #721c24;
        }}
    </style>
    <script>
        function toggleTest(id) {{
            const body = document.getElementById('test-body-' + id);
            body.classList.toggle('show');
        }}
    </script>
</head>
<body>
    <div class="container">
        <!-- Header -->
        <div class="header">
            <h1>🚀 Strands Swarm Evaluation Report</h1>
            <p>Generated on {datetime.now().strftime('%B %d, %Y at %I:%M %p')}</p>
        </div>
        
        <!-- Summary Statistics -->
        <div class="summary">
            <div class="stat-card">
                <div class="stat-value">{summary.get('total', 0)}</div>
                <div class="stat-label">Total Tests</div>
            </div>
            <div class="stat-card">
                <div class="stat-value">{summary.get('passed', 0)}</div>
                <div class="stat-label">Passed</div>
            </div>
            <div class="stat-card">
                <div class="stat-value">{summary.get('pass_rate', 0)*100:.1f}%</div>
                <div class="stat-label">Pass Rate</div>
            </div>
            <div class="stat-card">
                <div class="stat-value">{summary.get('avg_score', 0):.2f}</div>
                <div class="stat-label">Avg Score</div>
            </div>
        </div>
        
        <!-- Test Results -->
        <div class="results-section">
            <h2>📋 Test Results</h2>
            {test_cards}
        </div>
        
        <!-- Footer -->
        <div class="footer">
            <p>Powered by Strands Evaluator | Agent Swarm Evaluation Framework</p>
        </div>
    </div>
</body>
</html>"""
        
        return html
    
    def _build_test_cards(self, results: List[Dict]) -> str:
        """Build HTML for all test result cards"""
        cards = []
        
        for result in results:
            test_id = result.get('test_id', 'Unknown')
            passed = result.get('passed', False)
            overall_score = result.get('overall_score', 0)
            prompt = result.get('prompt', '')
            response = result.get('response', '')[:300] + '...' if len(result.get('response', '')) > 300 else result.get('response', '')
            
            status_class = 'pass' if passed else 'fail'
            status_icon = '✓' if passed else '✗'
            badge_html = f'<span class="badge {status_class}">{status_icon} {"PASS" if passed else "FAIL"}</span>'
            
            # Build dimension scores
            dimension_html = ''
            custom_scores = result.get('custom_scores', {})
            if custom_scores and 'dimensions' in custom_scores:
                dimension_html = '<div class="dimension-scores">'
                for dim_name, dim_data in custom_scores['dimensions'].items():
                    score = dim_data.get('score', 0)
                    reasoning = dim_data.get('reasoning', 'No reasoning provided')
                    
                    dimension_html += f"""
                    <div class="dimension-card">
                        <div class="dimension-name">{dim_name.replace('_', ' ')}</div>
                        <div class="dimension-score">{score:.2f}</div>
                        <div class="reasoning-box">{reasoning}</div>
                    </div>
                    """
                dimension_html += '</div>'
            
            card = f"""
            <div class="test-card">
                <div class="test-header {status_class}" onclick="toggleTest('{test_id}')">
                    <div>
                        <span class="test-title">{test_id}</span>
                        {badge_html}
                    </div>
                    <div class="test-score {status_class}">{overall_score:.2f}</div>
                </div>
                <div id="test-body-{test_id}" class="test-body">
                    <div class="test-section">
                        <h4>📝 Prompt</h4>
                        <div class="prompt-box">{prompt}</div>
                    </div>
                    
                    <div class="test-section">
                        <h4>💬 Response</h4>
                        <div class="response-box">{response}</div>
                    </div>
                    
                    <div class="test-section">
                        <h4>📊 Dimension Scores</h4>
                        {dimension_html if dimension_html else '<p>No dimension scores available</p>'}
                    </div>
                </div>
            </div>
            """
            cards.append(card)
        
        return '\n'.join(cards)


# Example usage
if __name__ == "__main__":
    # Test data
    test_results = [
        {
            'test_id': 'TEST_001',
            'prompt': 'Where is the ISS?',
            'response': 'The ISS is currently at latitude 23.45°, longitude -102.31°, altitude 408km.',
            'overall_score': 0.92,
            'passed': True,
            'custom_scores': {
                'dimensions': {
                    'accuracy': {
                        'score': 0.95,
                        'reasoning': 'Response provides accurate ISS location data with precise coordinates.'
                    },
                    'helpfulness': {
                        'score': 0.90,
                        'reasoning': 'Response directly answers the question with specific details.'
                    }
                }
            }
        }
    ]
    
    summary = {
        'total': 1,
        'passed': 1,
        'pass_rate': 1.0,
        'avg_score': 0.92
    }
    
    reporter = HTMLReporter()
    output_path = reporter.generate_report(test_results, summary, 'test_report.html')
    print(f"Generated report: {output_path}")
