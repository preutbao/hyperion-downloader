# Hyperion Downloader

A Python script to automatically download Leslie Howard's complete recordings of Franz Liszt's piano music from the `jsuh.tistory.com` archive.

This project was originally created by **preutbao** (June 2023) and later refactored to improve structure, readability, and robustness (October 2025).

## ⚠️ Disclaimer

This tool is for educational purposes only. The audio files accessed by this script are likely under copyright. Please support the artists and publishers by purchasing official recordings. The user of this script assumes all responsibility for any copyright infringement (from Hyperion Recording Label).

## Features

-   **Automated Scraping:** Traverses album pages on `jsuh.tistory.com` to find and download tracks.
-   **User-friendly CLI:** Prompts the user for the number of CDs to download and the desired save location.
-   **Intelligent File Handling:**
    -   Automatically creates organized folders for each album.
    -   Cleans up malformed filenames caused by character encoding issues.
    -   Correctly merges multi-part tracks (e.g., tracks split into `-1.mp3` and `-2.mp3`).
-   **Robust and Safe:** Uses modern Python practices like `pathlib` for cross-platform compatibility and `with open()` for safe file writing.

## Setup & Installation

1.  **Prerequisites:** Ensure you have Python 3.8+ installed.

2.  **Clone the repository:**
    ```sh
    git clone https://github.com/preutbao/hyperion-downloader.git
    ```

3.  **Navigate to the project directory:**
    ```sh
    cd hyperion-downloader
    ```

4.  **Install required packages:**
    ```sh
    pip install -r requirements.txt
    ```

## Usage

Simply run the script from your terminal:
```sh
python pirate.py
```
The script will then guide you through the necessary inputs.