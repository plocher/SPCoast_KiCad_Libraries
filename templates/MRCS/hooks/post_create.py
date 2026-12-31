"""Post-creation hook for the MRCS project template."""

from __future__ import annotations

from typing import Any


def post_create(context: dict[str, Any]) -> None:
    """
    Hook that runs after project creation.

    Args:
        context: Dict containing:
            - project_dir: Path to the created project
            - variables: Dict of all template variables and their values
            - template: Template metadata

    Returns:
        None
    """
    # Uncomment and modify as needed
    # import subprocess
    # from pathlib import Path

    # Example: Initialize git repository
    # subprocess.run(["git", "init"], cwd=context["project_dir"], check=True)

    # Example: Create README.md if it doesn't exist
    # readme_path = Path(context["project_dir"]) / "README.md"
    # if not readme_path.exists():
    #     readme_path.write_text(
    #         f"# {context['variables']['project_name']}\n\n"
    #         "Created with KiCad Library Manager\n"
    #     )

    # Print message to user
    print(f"Project {context['variables']['project_name']} created successfully!")
    print(f"Location: {context['project_dir']}")
