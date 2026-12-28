# template.py
# This script creates the empty folder and file skeleton for the
# AI Research & Report Generator. Run it from the project folder:
#
#     python template.py
#
# It does not write application code. Existing folders are left alone,
# and existing files are never overwritten, so the script is safe to
# run more than once.

from pathlib import Path


# The project folder is the folder that contains this script.
# Using the script location keeps the path relative and avoids a
# hardcoded absolute directory.
PROJECT_FOLDERS = [
    "src",
    "tests",
]

# These files start empty when they are missing. Fill them in later
# while following tutorial_flow.txt. If a file already exists, the
# script leaves its contents unchanged.
PROJECT_FILES = [
    "src/app.py",
    "src/graph.py",
    "src/nodes.py",
    "src/state.py",
    "src/prompts.py",
    "tests/test_project.py",
    ".env",
    ".env.example",
    ".gitignore",
    "README.md",
    "requirements.txt",
    "template.py",
    "tutorial_flow.txt",
]


def project_directory() -> Path:
    """Return the folder that contains this script."""
    return Path(__file__).resolve().parent


def create_folders(base_dir: Path) -> tuple[list[str], list[str]]:
    """Create each project folder inside the project directory.

    Returns two lists: folders that were created, and folders that
    already existed. An existing folder is not treated as an error.
    """
    created = []
    already_existed = []

    for folder_name in PROJECT_FOLDERS:
        folder_path = base_dir / folder_name
        if folder_path.exists():
            already_existed.append(folder_name)
        else:
            folder_path.mkdir(parents=True, exist_ok=True)
            created.append(folder_name)

    return created, already_existed


def create_files(base_dir: Path) -> tuple[list[str], list[str]]:
    """Create each project file only when it is missing.

    An existing file is left unchanged. This protects work that is
    already in the directory, including a real .env file.
    """
    created = []
    already_existed = []

    for file_name in PROJECT_FILES:
        file_path = base_dir / file_name
        if file_path.exists():
            already_existed.append(file_name)
        else:
            file_path.parent.mkdir(parents=True, exist_ok=True)
            file_path.touch()
            created.append(file_name)

    return created, already_existed


def print_group(title: str, items: list[str]) -> None:
    """Print one labeled list, or a short note when the list is empty."""
    print(title)
    if not items:
        print("  (none)")
        return

    for item in items:
        print(f"  - {item}")


def print_summary(
    created_folders: list[str],
    existing_folders: list[str],
    created_files: list[str],
    existing_files: list[str],
) -> None:
    """Print a beginner-friendly report of what the script did."""
    print("Project skeleton check complete.")
    print()
    print_group("Folders created:", created_folders)
    print()
    print_group("Folders already existed:", existing_folders)
    print()
    print_group("Files created:", created_files)
    print()
    print_group("Files already existed (left unchanged):", existing_files)
    print()
    print("Missing files are created empty on purpose. Existing files are not overwritten.")


def main() -> None:
    """Create the project skeleton in the folder that contains this script."""
    base_dir = project_directory()
    print(f"Creating the project skeleton in: {base_dir}")
    print()

    created_folders, existing_folders = create_folders(base_dir)
    created_files, existing_files = create_files(base_dir)
    print_summary(
        created_folders,
        existing_folders,
        created_files,
        existing_files,
    )


if __name__ == "__main__":
    main()
