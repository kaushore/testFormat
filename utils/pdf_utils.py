from playwright.async_api import async_playwright

async def launch_browser():
    try:
        playwright = await async_playwright().start()
        browser = await playwright.chromium.launch()
        return playwright, browser
    except Exception:
        import subprocess
        subprocess.run(["playwright", "install"], check=True)
        playwright = await async_playwright().start()
        browser = await playwright.chromium.launch()
        return playwright, browser

async def generate_pdf_from_html(html_content):
    playwright, browser = await launch_browser()
    try:
        page = await browser.new_page()
        await page.set_content(html_content)
        pdf_content = await page.pdf(format="A4", print_background=True)
        return pdf_content
    finally:
        await browser.close()
        await playwright.stop()
