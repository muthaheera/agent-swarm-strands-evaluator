# Agent Swarm Strands Evaluator

**Production-grade evaluation framework for Strands SDK multi-agent swarms**

[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

Evaluate your multi-agent swarms with simple config-driven evaluation, custom dimensions, and LLM-as-judge reasoning.

---

## 🚀 Quick Start

### Install

```bash
pip install git+https://github.com/muthaheera/agent-swarm-strands-evaluator.git
```

### Use

Create `evaluation_config.yaml`:

```yaml
swarm:
  module: swarm
  factory: create_swarm

tests:
  - manual: test_cases.json

evaluators:
  - custom:
      dimensions: [accuracy, helpfulness]
```

Run:

```bash
export ANTHROPIC_API_KEY=your_key
strands-eval --config evaluation_config.yaml
```

**Done!** Get comprehensive evaluation with reasoning.

---

## ✨ Features

- ✅ **Zero code changes** - Works with your existing swarm
- ✅ **Simple config** - Just 5-10 lines of YAML
- ✅ **Custom dimensions** - Define what matters to you
- ✅ **LLM-as-judge** - Intelligent evaluation with reasoning
- ✅ **Strands integration** - Built for Strands SDK
- ✅ **pip installable** - Easy to install and update

---

## 📖 Full Documentation

See [examples/](examples/) for complete examples and configurations.

---

## 📄 License

MIT License - See [LICENSE](LICENSE)

---

**Built for the Strands SDK community** 🚀
