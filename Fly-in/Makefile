run: install
	@venv/bin/python main.py

install:
	@if [ ! -d venv ]; then python3 -m venv venv; fi
	@if [ requirements.txt -nt venv/.installed ] \
	|| [ ! -f venv/.installed ]; then \
		venv/bin/pip install -r requirements.txt && \
		touch venv/.installed; \
	fi
	@echo "To activate the venv, run: source venv/bin/activate"

debug: install
	@venv/bin/python -m pdb main.py

lint: install
	@venv/bin/flake8 . --extend-exclude=venv,maps
	@venv/bin/mypy . --exclude='(^|/)(venv|maps)/' \
		--warn-return-any --warn-unused-ignores \
		--ignore-missing-imports --disallow-untyped-defs \
		--check-untyped-defs

simulation: install
	@venv/bin/python -c "from src.droning_around.handle_map import main_window; main_window()"

clean:
	find . -path './venv' -prune -o \
	\( \( -type d \( -name "__pycache__" -o \
	-name ".mypy_cache" -o -name ".pytest_cache" \) \) -o \
	\( -type f -name "*.pyc" \) \) \
	-exec rm -rf {} +

fclean: clean
	rm -rf venv

.PHONY: run install debug lint simulation clean fclean
