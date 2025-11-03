from argparse import ArgumentParser, Namespace
import asyncio
import os
import json
from typing import TypedDict

from playwright.async_api import Locator, Playwright, async_playwright

BASE_DIR = "Documents"
parser = ArgumentParser()
parser.add_argument("-d", "--documents", default="documents.json", type=str,
                    help="A JSON file with the lists of documents to download")
parser.add_argument("-f", "--formats", default="formats.json", type=str,
                    help="A JSON file with the documents' formats")

class Format(TypedDict):
    url: str
    dir: str

class SearchCriteria(TypedDict):
    contract_code: str
    market_segment: str
    state: str


class SiteHandler:
    def __init__(self, apw: Playwright, format: Format) -> None:
        self.__apw = apw
        self.__url = format.get("url")
        self.__base_dir = os.path.join(BASE_DIR, format.get("dir"))

    async def navigate(self) -> None:
        self.__browser = await self.__apw.chromium.launch(headless=False)
        self.__page = await self.__browser.new_page()
        await self.__page.goto(self.__url)

    async def close(self) -> None:
        await self.__page.close()
        await self.__browser.close()

    def locator(self, selector: str) -> Locator:
        return self.__page.locator(selector)

    async def pause(self) -> None:
        await self.__page.pause()

    async def wait(self, timeout: float) -> None:
        await self.__page.wait_for_timeout(timeout)

    async def search(self, criteria: SearchCriteria) -> None:
        # Search accordion
        search_accordion = self.locator("#search_criteria")

        if (await search_accordion.get_attribute("aria-selected")) == "false":
            await search_accordion.click()

        # Contract Code
        self.__contract_code = criteria.get("contract_code")
        await self.__page.fill(
            "#contractCode",
            ""
        )
        await self.__page.type(
            "#contractCode",
            self.__contract_code
        )

        # Market Segment
        self.__market_segment = criteria.get("market_segment")
        await self.__page.select_option(
            "#marketUnit",
            self.__market_segment
        )

        # Create download dir
        self.__download_dir = os.path.join(self.__base_dir, self.__market_segment)

        if not os.path.exists(self.__download_dir):
            os.makedirs(self.__download_dir)

        # State
        self.__state = criteria.get("state")
        await self.__page.select_option(
            "#state",
            self.__state
        )

        # Search Button
        await self.__page.click("#searchBtn")

    async def download(self) -> None:
        download_anchors = self.locator("a.download_image")

        if await download_anchors.count() == 0:
            print(
                f"No document available for Contract Code: {self.__contract_code}")

            return

        async with self.__page.expect_download() as download:
            await self.__page.click("a.download_image", force=True)

        value = await download.value
        download_path = os.path.join(
            self.__download_dir, f"{self.__contract_code} {value.suggested_filename}")
        await value.save_as(download_path)
        print(f"Downloaded document: {download_path}")


class Application:
    def __init__(self, args: Namespace) -> None:
        # Documents
        with open(args.documents, "r") as f:
            self.__documents = json.load(f)

        # Formats
        with open(args.formats, "r") as f:
            self.__formats = json.load(f)

    async def run(self) -> None:
        async with async_playwright() as apw:
            self.__apw = apw
            await self.__navigate_formats()

    async def __navigate_formats(self) -> None:
        for format in self.__formats:
            self.__format = self.__formats.get(format)
            await self.__navigate_documents()

    async def __navigate_documents(self) -> None:
        site = SiteHandler(self.__apw, self.__format)
        await site.navigate()

        for market_segment in self.__documents:
            for contract_code in self.__documents.get(market_segment):
                await site.search({
                    "contract_code": contract_code,
                    "market_segment": market_segment,
                    "state": "IN",
                })
                await site.wait(5000)
                await site.download()
                await site.wait(5000)

        await site.close()

if __name__ == "__main__":
    app = Application(parser.parse_args())
    asyncio.run(app.run())
