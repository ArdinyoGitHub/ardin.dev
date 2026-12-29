# ardin.dev

My software projects and game mods: https://ardinyogithub.github.io/ardin.dev/

- `projects.json` and `content/` hold the text, `build.py` turns them into the pages (Python, no dependencies).
- `update-stats.py` reads the download counts from CurseForge, Modrinth and Nexus Mods. A GitHub Action runs it every day and publishes the site.
- `scratch.py` draws the scratch-paper backgrounds from screenshots or source code (needs numpy and Pillow).

Preview locally: `python3 build.py && python3 -m http.server`
