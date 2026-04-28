# Contributing

Contributions are welcome!

1. Fork the repo and clone locally
2. `python -m venv .venv && source .venv/bin/activate`
3. `pip install -e . pytest`
4. Make changes and add tests
5. `pytest`
6. Open a pull request

## Good first issues

- Add more keywords to existing categories in `categories.py`
- Add a new category (e.g. Mobile, Game Dev, Blockchain)
- Add HTML export format with a searchable table
- Add `--exclude` flag to skip certain categories
- Add `--min-stars` flag to filter repos below a star threshold
