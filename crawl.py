from urllib.parse import urlparse, urljoin
from bs4 import BeautifulSoup
import asyncio
import aiohttp


def normalize_url(url):
    parsed = urlparse(url)
    
    full = f"{parsed.netloc}{parsed.path}".rstrip("/")
    return full.lower()


def get_h1_from_html(html):
    soup = BeautifulSoup(html, "html.parser")
    first_h1_tag = soup.find("h1")
    if first_h1_tag:
        return first_h1_tag.get_text(strip=True)
    return ""


def get_first_paragraph_from_html(html):
    soup = BeautifulSoup(html, "html.parser")
    first_p = soup.select_one("main p")
    if first_p:
        return first_p.get_text(strip=True)

    add_p = soup.select_one("p")
    if add_p:
        return add_p.get_text(strip=True)
    return ""


def get_urls_from_html(html, base_url):
    soup = BeautifulSoup(html, "html.parser")
    all_links = soup.find_all("a")
    if not all_links:
        return []

    urls = set()
    for link in all_links:
        href = link.get("href")
        if href:
            href = urljoin(base_url, href)
            urls.add(href)
    return list(urls)


def get_images_from_html(html, base_url):
    soup = BeautifulSoup(html, "html.parser")
    all_imgs = soup.find_all("img")
    if not all_imgs:
        return []

    imgs = set()
    for img in all_imgs:
        src = img.get("src")
        if src:
            src = urljoin(base_url, src)
            imgs.add(src)
    return list(imgs)


def extract_page_data(html, page_url):
    return {
        "url": page_url,
        "h1": get_h1_from_html(html),
        "first_paragraph": get_first_paragraph_from_html(html),
        "outgoing_links": get_urls_from_html(html, page_url),
        "image_urls": get_images_from_html(html, page_url),
    }


# ---- Async crawler ---------------------------------------------------------


class AsyncCrawler:
    def __init__(self, base_url, max_concurrency, max_pages):
        self.base_url = base_url
        self.base_domain = urlparse(base_url).netloc

        self.page_data = {}
        self.lock = asyncio.Lock()

        self.max_concurrency = max_concurrency
        self.semaphore = asyncio.Semaphore(max_concurrency)
        self.session = None

        self.max_pages = max_pages
        self.should_stop = False
        self.all_tasks = set()

    async def __aenter__(self):
        self.session = aiohttp.ClientSession()
        return self

    async def __aexit__(self, exc_type, exc, tb):
        await self.session.close()

    async def add_page_visit(self, normalized_url):
        if self.should_stop:
            return False

        async with self.lock:
            if normalized_url in self.page_data:
                return False
            
            not_none_pages = sum(1 for v in self.page_data.values() if v is not None)

            if not_none_pages >= self.max_pages:
                self.should_stop = True
                print("Reached maximum number of pages to crawl.")
                for task in self.all_tasks:
                    if not task.done():
                        task.cancel()
                return False

            self.page_data[normalized_url] = None
            return True

    async def get_html(self, url):
        async with self.session.get(url, headers={"User-Agent": "BootCrawler/1.0"}) as response:
            if response.status >= 400:
                raise Exception(f"bad response: {response.status}")
            content_type = response.headers.get("Content-Type", "")
            if "text/html" not in content_type:
                raise Exception("no text/html in response")
            return await response.text()

    async def crawl_page(self, current_url=None):
        if self.should_stop:
            return

        if current_url is None:
            current_url = self.base_url

 
        if urlparse(current_url).netloc != self.base_domain:
            return

        normalized_current_url = normalize_url(current_url)
        print(f"normalized url: {normalized_current_url}")

        is_new = await self.add_page_visit(normalized_current_url)
        if not is_new:
            return

        async with self.semaphore:
            try:
                page_html = await self.get_html(current_url)
                print(f"crawling: {current_url}")
                print(f"found {len(page_html)} bytes")
            except Exception as e:
                print(f"failed to crawl {current_url}: {e}")
                return

            page_info = extract_page_data(page_html, current_url)
            async with self.lock:
                self.page_data[normalized_current_url] = page_info

            links = get_urls_from_html(page_html, current_url)

        if self.should_stop:
            return

        tasks = set()
        for link in links:
            task = asyncio.create_task(self.crawl_page(link))
            tasks.add(task)
            self.all_tasks.add(task)

        if tasks:
            try:
                await asyncio.gather(*tasks, return_exceptions=True)
            finally:
                for task in tasks:
                    self.all_tasks.discard(task)

    async def crawl(self):
        await self.crawl_page(self.base_url)
        return self.page_data


async def crawl_site_async(base_url, max_concurrency, max_pages):
    async with AsyncCrawler(base_url, max_concurrency, max_pages) as crawler:
        return await crawler.crawl()