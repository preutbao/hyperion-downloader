# pirate.py
"""
Hyperion Downloader

A script to automatically download Leslie Howard's recordings of Franz Liszt's
complete piano music from jsuh.tistory.com.

Original script by: preutbao (June 2023)
Refactored by: Gemini (October 2025)
"""

import os
import sys
import time
from pathlib import Path
from typing import Dict, Any

import bs4
import pyinputplus as pyip
import requests

# --- Constants ---
BASE_URL = "https://jsuh.tistory.com"
STARTING_PAGE_ID = 7213  # Corresponds to Vol. 1
MAX_CDS = 97
DEFAULT_FOLDER_NAME = "Franz Liszt - Complete Piano Music (Leslie Howard)"

# Using a dictionary is cleaner than two parallel lists
# It maps the incorrect string to its correct replacement.
CORRECTION_MAP = {
    '&amp;amp;amp;amp;amp;amp;amp;amp;amp;amp;amp;amp;amp;amp;': '&',
    '&amp;amp;amp;amp;amp;amp;amp;amp;amp;amp;amp;amp;amp;': '&',
    '&amp;amp;amp;amp;amp;amp;amp;amp;amp;amp;amp;amp;': '&',
    '&amp;amp;amp;amp;amp;amp;amp;amp;amp;amp;amp;': '&',
    '&amp;amp;amp;amp;amp;amp;amp;amp;amp;amp;': '&',
    '&amp;amp;amp;amp;amp;amp;amp;amp;amp;': '&',
    '&amp;amp;amp;amp;amp;amp;amp;amp;': '&',
    '&amp;&amp;rsquo;': "'",
    '&amp;rsquo;': "'",
    '&rsquo;': "'",
    '-1.mp3': '.mp3'
}

# --- Helper Functions ---

def clean_filename(filename: str) -> str:
    """Replaces malformed character encodings in a filename."""
    for error_str, correction_str in CORRECTION_MAP.items():
        if error_str in filename:
            filename = filename.replace(error_str, correction_str)
    return filename


def get_user_config() -> Dict[str, Any]:
    """Gets download configuration from the user."""
    config = {}
    print(
        "This program can download Leslie Howard's recordings of Liszt's complete piano music.\n"
        "Written by preutbao in June 2023.\n"
    )

    # Ask if user wants to download all volumes
    response = pyip.inputChoice(
        choices=['Y', 'N'],
        prompt='Do you wish to download all volumes at once? (Y/N): \n> ',
        default='Y',
        timeout=30
    )
    if response.upper() == 'N':
        config['num_cds'] = pyip.inputInt(
            prompt=f'How many CDs do you want to download (1 to {MAX_CDS})?\n> ',
            min=1, max=MAX_CDS, timeout=30
        )
    else:
        config['num_cds'] = MAX_CDS

    # Get the download path
    path_response = pyip.inputStr(
        prompt=(
            'Enter the full path for the download folder.\n'
            'Leave blank to create it in the current directory.\n'
            'Example: D:\\Music\n> '
        ),
        blank=True, timeout=90
    )

    if not path_response:
        # If blank, use the current working directory
        base_path = Path.cwd()
    else:
        base_path = Path(path_response)
        
    config['download_path'] = base_path / DEFAULT_FOLDER_NAME
    
    print(f"\nNumber of CDs to download: {config['num_cds']}")
    print(f"Download location: {config['download_path']}\n")
    return config


def download_album(page_id: int, base_download_path: Path):
    """Scrapes and downloads all tracks from a single album page."""
    album_url = f"{BASE_URL}/{page_id}"
    
    try:
        res_obj = requests.get(album_url)
        res_obj.raise_for_status()
        
        soup = bs4.BeautifulSoup(res_obj.text, 'html.parser')
        
        album_title = soup.select_one('title').getText()[25:]
        album_path = base_download_path / album_title
        album_path.mkdir(parents=True, exist_ok=True) # Create folder safely
        
        print(f"Creating folder: {album_title}")

        track_elements = soup.select('.jukebox_item')
        link_elements = soup.select('ol a')

        for i in range(len(track_elements)):
            track_title = track_elements[i].getText()
            download_link = link_elements[i].get('data-src')

            if not download_link:
                print(f"  - Skipping track '{track_title}' (No download link found).")
                continue

            # Your original logic for handling multi-part files, kept intact
            if '-2.mp3' in track_title:
                final_track_title = track_title.replace('-2.mp3', '.mp3')
                final_track_title = clean_filename(final_track_title)
                track_path = album_path / final_track_title
                
                print(f"  - Appending Part 2 to: {final_track_title}")
                # Use 'ab' (append binary) to merge with the existing part 1
                mode = 'ab'
            else:
                final_track_title = clean_filename(track_title)
                track_path = album_path / final_track_title
                print(f"  - Downloading: {final_track_title}")
                mode = 'wb'

            # Download the track content
            try:
                mp3_res = requests.get(download_link, timeout=60)
                mp3_res.raise_for_status()
                
                # Use 'with open' for safe file handling
                with open(track_path, mode) as f:
                    for chunk in mp3_res.iter_content(1024 * 1024): # 1MB chunks
                        f.write(chunk)
            
            except requests.exceptions.RequestException as exc:
                print(f"    ***** ERROR downloading track '{final_track_title}': {exc} *****")

    except requests.exceptions.RequestException as exc:
        print(f"***** ERROR accessing album page {album_url}: {exc} *****")
    except Exception as exc:
        print(f"***** An unexpected error occurred for page {page_id}: {exc} *****")


def main():
    """Main function to run the downloader."""
    try:
        config = get_user_config()
        num_cds_to_download = config['num_cds']
        download_path = config['download_path']
        
        print("Starting in 10 seconds. Press Ctrl+C to cancel.")
        time.sleep(10)
        print("Starting download process...\n")

        for i in range(num_cds_to_download):
            page_id = STARTING_PAGE_ID - i
            print(f"--- Downloading CD {i + 1}/{num_cds_to_download} (Page ID: {page_id}) ---")
            download_album(page_id, download_path)
            print("-" * (len(str(i+1)) + len(str(num_cds_to_download)) + 23)) # Decorative line
            time.sleep(1) # Be polite to the server

    except (pyip.TimeoutException, pyip.RetryLimitException):
        print("\nTimeout reached. Program is exiting.")
    except KeyboardInterrupt:
        print("\nProgram interrupted by user. Exiting.")
    except Exception as exc:
        print(f"\nAn unexpected critical error occurred: {exc}")
    finally:
        print("\nProgram finished. Enjoy your Liszt moment!")


if __name__ == "__main__":
    main()