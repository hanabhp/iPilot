.PHONY: help install dev test lint typecheck clean voice writing_tools quota sensitivity ablation all

help:
	@echo "iPilot reproducibility targets"
	@echo "  install        install runtime dependencies"
	@echo "  dev            install dev dependencies (pytest, mypy, ruff)"
	@echo "  test           run unit tests"
	@echo "  lint           run ruff"
	@echo "  typecheck      run mypy"
	@echo ""
	@echo "Paper figures (each emits PDF + CSV to results/):"
	@echo "  voice          Figure 3, Table 2  (voice SLO)"
	@echo "  writing_tools  Figure 4           (writing quality)"
	@echo "  quota          Figure 5, Sec 5.4  (quota recovery)"
	@echo "  sensitivity    Figure 6           (V-sensitivity)"
	@echo "  ablation       Table 3"
	@echo "  all            full sweep (~25 min)"

install:
	pip install -e .

dev:
	pip install -e ".[dev]"

test:
	pytest tests/ --cov=src/ipilot --cov-report=term-missing

lint:
	ruff check src/ tests/ policies/ experiments/

typecheck:
	mypy src/ipilot

clean:
	rm -rf build/ dist/ *.egg-info/ .pytest_cache/ .mypy_cache/ .ruff_cache/ .coverage htmlcov/
	find . -type d -name __pycache__ -exec rm -rf {} +

voice:
	python experiments/run_experiment.py --scenario subway_morning --seeds 5 --policy ipilot reactive oracle ondevice cloudonly
	python experiments/analyze_results.py --figure voice_slo

writing_tools:
	python experiments/run_experiment.py --scenario writing_tools --seeds 5
	python experiments/analyze_results.py --figure writing_quality

quota:
	python experiments/run_experiment.py --scenario quota_pressure --seeds 5
	python experiments/analyze_results.py --figure quota_recovery

sensitivity:
	python experiments/run_experiment.py --scenario subway_morning --sweep V=10,50,100,500,1000
	python experiments/analyze_results.py --figure v_sensitivity

ablation:
	python experiments/run_experiment.py --scenario subway_morning --ablation predictor,gate,prewarm
	python experiments/analyze_results.py --table ablation

all: voice writing_tools quota sensitivity ablation
