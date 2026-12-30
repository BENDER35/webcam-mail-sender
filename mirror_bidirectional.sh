#!/bin/bash
#
# Bidirectional Mirror Script
# Mirrors this repository to both GitHub and GitLab automatically
#

set -e

# Repository directory
REPO_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

# Git remote names
GITHUB_REMOTE="github"
GITLAB_REMOTE="gitlab"

echo "=== Webcam Mail Sender - Bidirectional Mirror ==="
echo ""

# Check if we're in a git repository
if ! git -C "$REPO_DIR" rev-parse --is-inside-work-tree > /dev/null 2>&1; then
    echo "✗ Error: Not inside a git repository"
    exit 1
fi

# Get current branch
CURRENT_BRANCH=$(git -C "$REPO_DIR" branch --show-current)
echo "Current branch: $CURRENT_BRANCH"

# Function to push to a remote
push_to_remote() {
    local remote_name=$1
    local description=$2
    
    echo "Pushing to $remote_name ($description)..."
    
    # Check if remote exists
    if ! git -C "$REPO_DIR" remote get-url "$remote_name" > /dev/null 2>&1; then
        echo "  ! Remote '$remote_name' not found, skipping"
        return 1
    fi
    
    # Push current branch
    # GitLab may reject simple pushes if the branch doesn't exist on remote
    # Use: git push <remote> <branch> - this works for existing branches
    # For new repos, we may need to set upstream first
    
    # Try pushing the current branch
    local PUSH_RESULT=0
    if git -C "$REPO_DIR" push "$remote_name" "$CURRENT_BRANCH" 2>&1; then
        echo "  ✓ $remote_name pushed successfully"
        return 0
    else
        # If push fails, try setting upstream and pushing again
        echo "  ⚠ Direct push failed, trying upstream setup..."
        git -C "$REPO_DIR" push --set-upstream "$remote_name" "$CURRENT_BRANCH" 2>&1 && {
            echo "  ✓ $remote_name pushed with upstream setup"
            return 0
        }
        echo "  ✗ $remote_name push failed"
        return 1
    fi
}

# Push to GitHub
echo ""
echo "--- Pushing to GitHub ---"
if git -C "$REPO_DIR" remote get-url "$GITHUB_REMOTE" > /dev/null 2>&1; then
    push_to_remote "$GITHUB_REMOTE" "GitHub repository"
else
    echo "  ! GitHub remote not configured, adding..."
    git -C "$REPO_DIR" remote add "$GITHUB_REMOTE" "https://github.com/BENDER35/webcam-mail-sender.git" 2>/dev/null
    push_to_remote "$GITHUB_REMOTE" "GitHub repository"
fi

# Push to GitLab
echo ""
echo "--- Pushing to GitLab ---"
if git -C "$REPO_DIR" remote get-url "$GITLAB_REMOTE" > /dev/null 2>&1; then
    push_to_remote "$GITLAB_REMOTE" "GitLab repository"
else
    echo "  ! GitLab remote not configured, adding..."
    git -C "$REPO_DIR" remote add "$GITLAB_REMOTE" "https://gitlab.com/BENDER_5000/webcam-mail-sender.git" 2>/dev/null
    push_to_remote "$GITLAB_REMOTE" "GitLab repository"
fi

# Also push tags
echo ""
echo "--- Pushing tags ---"
for remote in "$GITHUB_REMOTE" "$GITLAB_REMOTE"; do
    if git -C "$REPO_DIR" remote get-url "$remote" > /dev/null 2>&1; then
        echo "Pushing tags to $remote..."
        git -C "$REPO_DIR" push "$remote" --tags 2>&1 && echo "  ✓ Tags pushed to $remote" || echo "  ⚠ Tags push to $remote failed"
    fi
done

echo ""
echo "=== Mirror complete ==="
echo "Changes have been mirrored to both GitHub and GitLab."
echo ""
echo "GitHub: https://github.com/BENDER35/webcam-mail-sender"
echo "GitLab: https://gitlab.com/BENDER_5000/webcam-mail-sender"
