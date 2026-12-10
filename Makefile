install:
	python -m venv .venv && . .venv/bin/activate && pip install -r requirements.txt
test:
	python -m pytest -q
run:
	uvicorn app.main:app --reload
demo:
	python scripts/simulator.py

