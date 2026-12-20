.PHONY: install test lint format run docker

install:
	python -m pip install -r requirements.txt pytest

test:
	python -m pytest -q

lint:
	ruff check .
	ruff format --check .

format:
	ruff check --fix .
	ruff format .

run:
	streamlit run app.py

docker:
	docker build -t multilingual-public-info-accessibility .
	docker run --rm -p 8501:8501 multilingual-public-info-accessibility
