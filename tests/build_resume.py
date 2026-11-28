"""Export the printable résumé from the exact generated source."""
from verify import ROOT, embedded_html
from playwright.sync_api import sync_playwright
import argparse

parser = argparse.ArgumentParser()
parser.add_argument('--chromium',default='/usr/bin/chromium')
args = parser.parse_args()
with sync_playwright() as pw:
    browser = pw.chromium.launch(executable_path=args.chromium,args=['--no-sandbox'])
    page = browser.new_page()
    page.set_content(embedded_html(ROOT/'resume.html'))
    page.pdf(path=str(ROOT/'assets/resume.pdf'),prefer_css_page_size=True,print_background=False)
    browser.close()
