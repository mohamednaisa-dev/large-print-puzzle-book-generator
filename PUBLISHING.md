# Publishing

The package is not on PyPI yet. Install from git:

```bash
pip install "git+https://github.com/mohamednaisa-dev/largeprint-puzzles.git"
```

To publish later:

1. Create the `largeprint-puzzles` project on PyPI.
2. Add a trusted publisher for this GitHub repository, workflow `publish.yml`, environment `pypi`.
3. Tag a release, for example `v0.1.0`, and publish the GitHub release.

The publish workflow runs only for a published GitHub release. It does not publish from a normal push or pull request.
