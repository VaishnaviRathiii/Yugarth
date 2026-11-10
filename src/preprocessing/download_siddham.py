
"""Download and extract the Siddham Texts Archive."""

import hashlib
import urllib.request
import zipfile
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]

DATA_DIR = PROJECT_ROOT / "data" / "raw" / "siddham"
EXTRACT_DIR = DATA_DIR / "extracted"
ZIP_PATH = DATA_DIR / "Siddham_Texts_Archive_20190221.zip"

DOWNLOAD_URL = (
    "https://zenodo.org/records/2574756/files/"
    "Siddham%20Texts%20Archive%2020190221.zip?download=1"
)

EXPECTED_MD5 = "6fac453e45e69975e84c68ccb9eb1162"
EXPECTED_XML_COUNT = 427


def calculate_md5(file_path):
    """Calculate the MD5 checksum of a file."""
    digest = hashlib.md5()

    with open(file_path, "rb") as file:
        for chunk in iter(lambda: file.read(8192), b""):
            digest.update(chunk)

    return digest.hexdigest()


def download_dataset():
    """Download the archive from Zenodo."""
    DATA_DIR.mkdir(parents=True, exist_ok=True)

    if ZIP_PATH.exists():
        print("Archive already downloaded.")
    else:
        print("Downloading Siddham dataset from Zenodo...")

        request = urllib.request.Request(
            DOWNLOAD_URL,
            headers={"User-Agent": "YUGARTH-Dataset-Downloader/1.0"},
        )

        with urllib.request.urlopen(request, timeout=60) as response:
            with open(ZIP_PATH, "wb") as output:
                while True:
                    chunk = response.read(8192)
                    if not chunk:
                        break
                    output.write(chunk)

    actual_md5 = calculate_md5(ZIP_PATH)

    if actual_md5 != EXPECTED_MD5:
        ZIP_PATH.unlink(missing_ok=True)
        raise ValueError("Dataset checksum verification failed!")

    print("Dataset checksum verified successfully.")


def extract_dataset():
    """Extract XML files into the Siddham dataset folder."""
    EXTRACT_DIR.mkdir(parents=True, exist_ok=True)

    existing_files = list(EXTRACT_DIR.glob("*.xml"))

    if len(existing_files) == EXPECTED_XML_COUNT:
        print("All 427 XML files already exist. Extraction skipped.")
        return

    print("Extracting Siddham XML files...")

    extracted_count = 0

    with zipfile.ZipFile(ZIP_PATH, "r") as archive:
        for member in archive.infolist():
            if not member.filename.lower().endswith(".xml"):
                continue

            # Keep only the filename, not any archive directory path.
            filename = Path(member.filename).name

            if not filename:
                continue

            destination = EXTRACT_DIR / filename

            with archive.open(member) as source:
                with open(destination, "wb") as output:
                    output.write(source.read())

            extracted_count += 1

    actual_count = len(list(EXTRACT_DIR.glob("*.xml")))

    if extracted_count != EXPECTED_XML_COUNT:
        raise ValueError(
            f"Expected 427 XML files, extracted {extracted_count}."
        )

    if actual_count != EXPECTED_XML_COUNT:
        raise ValueError(
            f"Expected 427 XML files in destination, found {actual_count}."
        )

    print(f"Successfully extracted {actual_count} XML files.")


def main():
    download_dataset()
    extract_dataset()
    print("Siddham dataset setup completed successfully.")


if __name__ == "__main__":
    main()
