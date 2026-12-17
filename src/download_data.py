
"""Download the original dataset from UCI.

Run: python -m src.download_data
"""

import io
import urllib.request
import zipfile

from src.data_loader import RAW_DIR

URL = "https://archive.ics.uci.edu/static/public/320/student+performance.zip"

FILES = [
    "student-mat.csv",
    "student-por.csv",
    "student.txt",
]


def main():
    RAW_DIR.mkdir(parents=True, exist_ok=True)

    with urllib.request.urlopen(URL, timeout=60) as response:
        outer = zipfile.ZipFile(io.BytesIO(response.read()))

    # The downloaded ZIP contains another ZIP file.
    inner = zipfile.ZipFile(
        io.BytesIO(outer.read("student.zip"))
    )

    for name in FILES:
        target = RAW_DIR / name

        if target.exists():
            print("Already there, not replaced:", name)
            continue

        target.write_bytes(inner.read(name))
        print("Saved", name)


if __name__ == "__main__":
    main()
