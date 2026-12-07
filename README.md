**English** | [한국어](README_ko.md)

# PS5 Unity Texture Tool (Flet)

Python/Flet GUI tool for PS5 Unity textures:

- Texture preview
- Single extract
- Batch extract (folder)
- Single import
- Batch import (folder). Extracted filenames identify the serialized file and PathID. Legacy PathID/name matches are used only when unique.
- `config.json` persistence (recent paths, settings, operation history)
- Auto-detect swizzle/mip metadata per texture
- Manual override for swizzle/BC mode/pipe/xor/offset

## Requirements

- Python 3.12+
- Windows (tested)

Install:

```powershell
python -m pip install -r requirements.txt
```

## Run

```powershell
python app.py
```

## Notes

- The app contains its own local PS5 texture core (`ps5_tool/ps5_core.py`); it does not import from `Unity_Font_Replacer`.
- Crunched formats (`DXT1Crunched`, `DXT5Crunched`) are handled via UnityPy decode path.
- Import saves to `Output Bundle Path`; original bundle is not overwritten unless you choose the same path.

## Config

`config.json` is created in project root and stores:

- recent bundle paths
- last extract/import paths
- global preview settings
- per-texture override settings
- operation history

## Unity affiliation and use

This is an independent project. It is not affiliated with, sponsored by, or endorsed by Unity Technologies. Unity and related marks are trademarks of Unity Technologies or its affiliates.

This software is provided as is, without warranty, under the [project license](LICENSE) and to the extent permitted by applicable law. Use it at your own risk, work on backups, and only use it with content you are authorized to access or modify. The project license does not grant rights to third-party content or components.
