.PHONY: test build validate clean

test:
	python -m unittest discover -s tests -v
	node --test tests-js/*.test.cjs

build:
	python scripts/build.py --output dist

validate: build
	python scripts/validate_site.py dist

clean:
	rm -rf dist __pycache__ scripts/__pycache__ tests/__pycache__
