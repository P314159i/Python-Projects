.PHONY: run

run:
	@if [ ! -d venv2 ]; then python3 -m venv venv2; fi
	@if [ requirements.txt -nt venv2/.installed ] \
	|| [ ! -f venv2/.installed ]; then \
		venv2/bin/pip install -r requirements.txt && \
		touch venv2/.installed; \
	fi
	@venv2/bin/python main.py