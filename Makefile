.PHONY: build test demo grafico serve assets check clean

build:
	./bin/ara130 --version

test:
	python3 -m unittest discover -s tests -v

demo:
	./bin/ara130 demo

grafico:
	./bin/ara130 grafico assets/grafico.svg

serve:
	./bin/ara130 serve

assets:
	python3 tools/make_assets.py

check: test
	./bin/ara130 grafico /tmp/ara130-grafico-check.svg
	diff assets/grafico.svg /tmp/ara130-grafico-check.svg
	./bin/ara130 demo > /dev/null
	./bin/ara130 planejar exemplo/rotina.json > /dev/null

clean:
	find . -name __pycache__ -type d -prune -exec rm -rf {} +
