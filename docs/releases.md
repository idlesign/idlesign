# Updating the profile

Publish this directory as the public repository `idlesign/idlesign` with `README.md` at its root.
Wait for <https://idlesign.github.io/releases.json> to be published before enabling the workflow.

The workflow runs at 00:47, 06:47, 12:47 and 18:47 UTC or on manual dispatch. The built-in
GitHub token needs permission to push the README to the default branch. The workflow never
writes to the website or to application repositories. It commits only a changed table.

Keep the two release markers in place. Everything outside them is maintained manually.
To preview the update with Python 3.12+ from this repository and an adjacent local site build:

```bash
python3 -m scripts.update < ../idlesign.github.io/releases.json
```

To run the offline tests with pytest installed, use `python3 -m pytest -q`.
If GitHub pauses the schedule after 60 days of inactivity, re-enable it in Actions.
