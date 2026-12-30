.PHONY: test verify

test:
	python3 -m unittest discover -s tests -v

verify: test
	python3 ./guards/verify_clean_repository_perimeter.py .
