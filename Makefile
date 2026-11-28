.PHONY: assets test clean

assets:
	python scripts/build_assets.py

test:
	PYTHONPATH=src pytest -q

clean:
	rm -rf .pytest_cache src/orth_edit/__pycache__ tests/__pycache__
