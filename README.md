# boot_scraper

A lightweight, Python-based web scraper for extracting data from **static websites**.  
The project is designed to be simple, configurable, and easy to extend, with a command-line interface that allows you to control crawl limits and concurrency.

## Features

- Scrape static HTML websites (no JavaScript rendering)
- Command-line interface (CLI) for runtime configuration
- Configurable maximum number of pages to crawl
- Configurable maximum concurrency for parallel requests
- Optional asynchronous crawling for improved performance
- Export scraped results to CSV
- Modular codebase for easy customization

## Requirements

- Python 3.8+
- Standard Python libraries and commonly used scraping packages

*(No external dependency file is required.)*

## Usage

Run the scraper from the command line and specify the target website and crawl limits:

```bash
python main.py --url https://example.com --max-concurrency 10 --max-pages 200
