# Mandatory Git-history cleanup before public release

## Why this is required

The PowerPoint presentation was removed from the current cleanup branch because the repository did not contain proof that all embedded third-party material can be redistributed publicly. A GitHub branch-tip inventory on 2026-11-30 found **20 branches**, and the presentation was present at every branch tip before this cleanup. A normal delete commit does not remove older Git objects or copies reachable from other branches and tags.

The main branch is protected. The GitHub connector used for this change can create branches, update files, and open/merge pull requests, but it does not provide a safe, authorized all-refs history rewrite/force-push operation. The purge must be performed by the repository owner or an administrator with appropriate permissions. The repository is currently Public while the presentation remains reachable from older branches; change visibility to Private before running the purge.

## Owner-run cleanup procedure

Coordinate with all collaborators first. Close or retarget open pull requests, record existing tags/releases, and temporarily allow the authorized maintainer to force-push the protected default branch. Then use a fresh mirror clone and filter the presentation path from all refs:

```bash
git clone --mirror https://github.com/pritum120753/EpiScope.git
cd EpiScope.git

python -m pip install git-filter-repo

git filter-repo --path docs/EpiScope_Presentation.pptx --invert-paths

# git-filter-repo may remove the origin remote as a safety measure.
git remote add origin https://github.com/pritum120753/EpiScope.git

# This rewrites every local branch/tag ref in the mirror.
git push --force --mirror origin
```

Afterward:

1. Verify the presentation path is absent from every branch and tag using `git rev-list --objects --all` and GitHub's branch/tag pages.
2. Re-run Gitleaks over all refs with a full-history checkout.
3. Review old pull-request refs and cached GitHub views. GitHub may retain references or cached objects that are not ordinary branch/tag refs; contact GitHub Support if an old commit or PR still exposes the files.
4. Restore branch protection and force-push restrictions immediately.
5. Re-run CI, deployment checks, and verify the public repository and LICENSE detection.

## Important limitations

- This rewrites commit IDs across the repository. Existing clone histories, open PRs, branch protections, tags, and collaborator branches will need coordination and may need to be recreated.
- A Gitleaks pass checks for secret-like patterns; it does not prove that no real health/patient data or personally identifiable information exists.
- Do not make the repository public until the purge, security scan, and human review are complete.
