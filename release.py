import os
import requests
import sys

def upload_release(repo_name, tag, file_path, token):
    headers = {
        "Authorization": f"token {token}",
        "Accept": "application/vnd.github.v3+json"
    }

    # 1. Create Release
    print(f"Creating release {tag} for {repo_name}...")
    release_url = f"https://api.github.com/repos/{repo_name}/releases"
    data = {
        "tag_name": tag,
        "name": f"Release {tag}",
        "body": "Automated release by Antigravity AI",
        "draft": False,
        "prerelease": False
    }
    
    response = requests.post(release_url, headers=headers, json=data)
    if response.status_code == 201:
        release_id = response.json()["id"]
        upload_url_template = response.json()["upload_url"]
        print(f"Release created! ID: {release_id}")
    elif response.status_code == 422:
        # Already exists, fetch it
        print("Release already exists, fetching ID...")
        response = requests.get(release_url, headers=headers)
        release_id = [r["id"] for r in response.json() if r["tag_name"] == tag][0]
        upload_url_template = [r["upload_url"] for r in response.json() if r["tag_name"] == tag][0]
    else:
        print(f"Failed to create release: {response.text}")
        return

    # 2. Upload Asset
    file_name = os.path.basename(file_path)
    # Clean up upload_url (remove {?name,label})
    upload_url = upload_url_template.split("{")[0] + f"?name={file_name}"
    
    print(f"Uploading {file_name}...")
    with open(file_path, "rb") as f:
        headers["Content-Type"] = "application/octet-stream"
        response = requests.post(upload_url, headers=headers, data=f)
        
    if response.status_code == 201:
        print(f"Successfully uploaded to https://github.com/{repo_name}/releases/tag/{tag}")
    else:
        print(f"Upload failed: {response.text}")

if __name__ == "__main__":
    if len(sys.argv) < 5:
        print("Usage: uv run release.py <repo_user/repo_name> <tag> <file_path> <token>")
        sys.exit(1)
        
    upload_release(sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4])
