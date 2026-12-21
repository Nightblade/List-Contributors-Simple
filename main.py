"""
Retrieves and writes a plain-text list of GitHub login IDs from the contributors of the
specified repositories.

Args (taken from environment variables passed from the "with" block of the workflow):
    INPUT_REPO_NAMES (str): A list of one or more repo names (use "|" syntax in workflow).
    INPUT_OUTPUT_FILE (str): Name of the output file.
    INPUT_ACCESS_TOKEN (str): GitHub access token.

Returns:
    None

Raises:
    ValueError: If any of the required environment variables are empty.
"""

import os

from github import Auth, Github

__app_name__ = "List Contributors Simple"
__version__ = "1.1.3"


env_vars = [
    "INPUT_REPO_NAMES",
    "INPUT_OUTPUT_FILE",
    "INPUT_ACCESS_TOKEN",
]

# print app name and version
print(f"::notice::{__app_name__} {__version__}")

# get input from environment variables
repo_names: str | None = os.environ.get("INPUT_REPO_NAMES")
output_file: str | None = os.environ.get("INPUT_OUTPUT_FILE")
access_token: str | None = os.environ.get("INPUT_ACCESS_TOKEN")

# raise an error if any of the required environment variables are None or ""
for v, e in zip([repo_names, output_file, access_token], env_vars):
    if v is None or v == "":
        print(f"::error::{e} is required.")
        raise ValueError(f"{e} is required.")

workspace_path: str = os.environ.get("GITHUB_WORKSPACE") or "."

g: Github = Github(auth=Auth.Token(access_token))

# listify repo_names
repo_list: list[str] = repo_names.splitlines()

# for each non-empty repo in repo_names, get each contributor in repo, get their login ID,
# append to the output file
for repo in repo_list:
    repo = repo.strip()
    if not repo:
        continue
    print(f"::notice::Fetching repo '{repo}'")
    r = g.get_repo(repo)
    contributors = r.get_contributors()
    count: int = 0
    with open(os.path.join(workspace_path, output_file), "a", encoding="utf-8") as f:
        for c in contributors:
            f.write(f"{c.login}\n")
            count += 1
    print(f"::notice::{count} lines written.")
