import sys
import asyncio
from urllib.parse import urlparse       

from csv_report import write_csv_report 
from crawl import crawl_site_async,normalize_url,extract_page_data,get_urls_from_html ,get_h1_from_html,get_first_paragraph_from_html,get_images_from_html 


async def main():
  
    if len(sys.argv) < 2:
        print("no website provided")
        sys.exit(1)
    if len(sys.argv) == 2:
        print("no max concurrency and max pages provided")
        sys.exit(1)
    if len(sys.argv) == 3:
        print("no max pages provided")
        sys.exit(1)
    if len(sys.argv) > 4:
        print("too many arguments provided")
        sys.exit(1)

    base_url = sys.argv[1]
    max_concurrency = int(sys.argv[2])
    max_pages = int(sys.argv[3])

    print(f"starting crawl of: {base_url}")

    result = await crawl_site_async(base_url, max_concurrency, max_pages)   
    for page in result.values():
        if page is None:
            continue
        print(f"- {page['url']}: {len(page['outgoing_links'])} outgoing links")

    write_csv_report(result)


if __name__ == "__main__":
    asyncio.run(main())