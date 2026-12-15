# Anthem PDF Downloader

A Python browser automation utility for batch downloading and organizing insurance PDF documents from Anthem websites using asynchronous Playwright.

This project was developed as a proof of concept for a potential Upwork client, demonstrating the automation of repetitive document search, retrieval, and organization tasks.

## Dev Stack

* [Python 3.12](https://www.python.org/downloads/)
* [Playwright](https://playwright.dev/python/)
* [asyncio](https://docs.python.org/3/library/asyncio.html)
* [argparse](https://docs.python.org/3/library/argparse.html)

## Features

* Automated browser navigation and form interaction.
* Batch document searches by contract code and market segment.
* Support for SBC and SOB document portals.
* JSON-based configuration.
* Automated PDF downloads and directory organization.
* Command-line interface.
* Asynchronous browser automation.

## Local Install

```shell
python3.12 -m venv venv
. venv/bin/activate
pip install -U pip
pip install -r requirements.txt
playwright install chromium
```

## Configuration

* [documents.json](documents.json): Contract codes grouped by market segment.
* [formats.json](formats.json): Document source URLs and destination directories.

## Usage

Run with the default configuration:

```shell
python app
```

Run with custom configuration files:

```shell
python app -d documents.json -f formats.json
```

Display available command-line arguments:

```shell
python app --help
```

## Output

Downloaded documents are organized by document format and market segment.

```text
Documents/
├── SBC/
│   ├── Small Group/
│   └── ABF/
└── Plan-Summaries/
    ├── Small Group/
    └── ABF/
```

Each downloaded file is prefixed with its corresponding contract code.

## Notes

* The project uses the asynchronous Playwright API with sequential batch processing.
* The current implementation targets the state of Indiana.
* Chromium runs in headed mode for demonstration and debugging purposes.
* Changes to the target websites may require updates to browser selectors and automation logic.
* This project is an independent proof of concept and is not affiliated with Anthem.

## License

[MIT License](LICENSE).
