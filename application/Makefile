IMAGE=secureme:local

build:
	docker build -t $(IMAGE) .

run:
	docker run --rm -p 5000:5000 \
	  --env-file .env \
	  -v ~/.aws:/root/.aws:ro \
	  $(IMAGE)

up: build run
