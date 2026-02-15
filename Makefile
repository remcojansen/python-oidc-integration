playwright-install:
	.venv/bin/python -m playwright install chromium --with-deps

fmt:
	.venv/bin/black .

lint:
	.venv/bin/flake8 --exclude=.venv --max-line-length=88 --ignore=E501 .

up:
	docker-compose up --build -d

down:
	docker-compose down
