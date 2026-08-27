import requests
from bs4 import BeautifulSoup


def get_book_cover_image_url(isbn: str) -> str:
    """Get the cover image URL for a book using its ISBN."""
    resp = requests.get(f"https://isbnsearch.org/isbn/{isbn}")
    print("Fetching image for ISBN:", isbn)
    if resp.status_code != 200:
        return ""
    soup = BeautifulSoup(resp.content, "html.parser")
    img_div = soup.find("div", {"class": "image"})
    if img_div:
        img_tag = img_div.find("img")
        if img_tag and "src" in img_tag.attrs:
            print("Found image URL:", img_tag["src"])
            return img_tag["src"]
    print("No div")
    return ""
