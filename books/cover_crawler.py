import os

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


def get_book_cover_image_url_from_google_books(isbn: str) -> str:
    """Get the cover image URL for a book using its ISBN from Google Books API."""
    api_key = os.getenv("GOOGLE_BOOKS_API_KEY")
    url = f"https://www.googleapis.com/books/v1/volumes?q=isbn:{isbn}&key={api_key}"
    response = requests.get(url)
    if response.status_code == 200:
        data = response.json()
        if "items" in data and len(data["items"]) > 0:
            for i in range(len(data["items"])):
                volume_info = data["items"][i]["volumeInfo"]
                if "imageLinks" in volume_info and "thumbnail" in volume_info["imageLinks"]:
                    return volume_info["imageLinks"]["thumbnail"]
    print("No image in Google API found for ISBN:", isbn)
    return ""
