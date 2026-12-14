# Installation

Python 3.10 or later and `git` on the path are required. The distribution is named `eureka-lab`; the Python package you import is `sandbox_science`. Dependencies are `numpy`, `pydantic` and `GitPython`. Resource limits use the Linux `resource` module.

Install from GitHub:

```bash
pip install git+https://github.com/Automate-Capture/eureka-lab.git
```

The package is not published to PyPI.

## Development install

```bash
git clone https://github.com/Automate-Capture/eureka-lab.git
cd eureka-lab
pip install -e ".[dev]"
pytest -q
```
