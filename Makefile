.PHONY: test demo serve grafico check assets

test:
	PYTHONPATH=src python3 -m unittest discover -s tests -v

demo:
	./bin/ara493 demo

serve:
	./bin/ara493 serve

grafico:
	./bin/ara493 grafico

assets:
	python3 tools/make_assets.py

check: test demo
	./bin/ara493 grafico /tmp/ara493-grafico.svg
	diff assets/grafico.svg /tmp/ara493-grafico.svg
