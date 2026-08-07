import os
from datetime import datetime


def save_report(title, content):

    folder = "reports"

    if not os.path.exists(folder):
        os.makedirs(folder)

    filename = datetime.now().strftime(
        "scan_report_%Y-%m-%d_%H-%M-%S.txt"
    )

    filepath = os.path.join(folder, filename)

    with open(filepath, "w") as file:

        file.write("=" * 50 + "\n")
        file.write("CYBERSECURITY TOOLKIT REPORT\n")
        file.write("=" * 50 + "\n\n")

        file.write(f"Title : {title}\n")

        file.write(
            f"Generated : {datetime.now()}\n\n"
        )

        file.write(content)

    return filepath
