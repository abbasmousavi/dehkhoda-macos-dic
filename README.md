# Dehkhoda Dictionary for macOS

The comprehensive Persian dictionary *لغت‌نامه دهخدا* by Ali-Akbar Dehkhoda
(1879–1955), packaged as a native macOS `.dictionary` bundle for use inside
**Dictionary.app**, Spotlight, and the system-wide Look Up / three-finger
tap gesture.

- **240,585** unique Persian headwords
- **343,457** total entries (multiple senses grouped per word)
- Full RTL layout, light & dark mode, abbreviation table in the front matter

![Dehkhoda Dictionary open in Dictionary.app](resources/dic-app.png)

---

## Install (pre-built)

The fastest way to use the dictionary — no build tools required.

1. Download `Dehkhoda Dictionary 1.0.0.dmg` from the [latest
   release](../../releases/latest).
2. Open the DMG and run **Install.command** (or drag the `.dictionary`
   bundle into `~/Library/Dictionaries/` manually).
3. Open **Dictionary.app → Settings** and enable *Dehkhoda Dictionary*.

That's it. You can now look up Persian words from any macOS app (Safari, Mail,
Notes, etc.) using **Ctrl + Cmd + D** or a three-finger tap on the trackpad.

![Inline lookup popup in Safari](resources/lookup.png)

---

## Build from source

You only need this path if you want to modify the styling, the XML conversion
logic, or regenerate the bundle yourself.

### Prerequisites

- macOS with **Python 3** (pre-installed)
- **Xcode Command Line Tools**: `xcode-select --install`
- **Apple's Dictionary Development Kit** (see below — not redistributable)
- **`database.db`** — the source SQLite file (see below)

### 1. Download the Dictionary Development Kit

Apple does not permit redistribution of the DDK, so it is not included in this
repository. You have to download it yourself from Apple Developer:

1. Sign in at <https://developer.apple.com/download/all/>
   (a free Apple ID is enough — you do not need a paid developer account).
2. Search for **"Additional Tools for Xcode"** and download the latest
   release (e.g. `Additional_Tools_for_Xcode_*.dmg`).
3. Mount the DMG and copy the `Dictionary Development Kit` folder into the
   root of this repository, so the layout becomes:

```
Dic/
├── DehkhodaDictionary/
├── Dictionary Development Kit/     ← the folder you just copied
│   └── bin/build_dict.sh
├── database.db
└── README.md
```

> If you prefer to keep the DDK elsewhere on disk, set `DDK_PATH` when
> running make, e.g. `make build DDK_PATH=/path/to/Dictionary\ Development\ Kit`.

### 2. Get the source database

`database.db` (~256 MB) is too large for git and is distributed as a release
asset. Download `database.db` from the [latest
release](../../releases/latest) and place it in the repository root (same
level as this README).

Expected schema:

```sql
CREATE TABLE words (
  id INTEGER PRIMARY KEY,
  word TEXT,
  pron_guide TEXT,
  pos_guide TEXT,
  type TEXT,
  explanation TEXT,
  diff TEXT,
  diff2 TEXT
);
```

### 3. Build

```sh
cd DehkhodaDictionary

# Full build (~310 MB XML → ~160 MB .dictionary bundle, ~2 min on an M-series Mac)
make xml
make build
make install

# Or, for a fast test build of the first 1,000 rows:
python3 generate_xml.py 1000
make build
make install
```

Then open **Dictionary.app → Settings** and enable *Dehkhoda Dictionary*.

### Makefile targets

| Target        | What it does                                                      |
|---------------|-------------------------------------------------------------------|
| `make xml`    | Runs `generate_xml.py`, writing `Dehkhoda.xml`                    |
| `make build`  | Runs the DDK to produce the `.dictionary` bundle in `./objects/`  |
| `make install`| Copies the bundle to `~/Library/Dictionaries/`                    |
| `make clean`  | Removes `./objects/` and the generated XML                        |

---

## Project layout

```
Dic/
├── DehkhodaDictionary/          # build sources
│   ├── generate_xml.py          # SQLite → Apple Dictionary XML
│   ├── Dehkhoda.css             # all styling (RTL, light + dark)
│   ├── DehkhodaInfo.plist       # bundle metadata
│   ├── Makefile                 # build pipeline
│   └── OtherResources/          # optional extra assets for the bundle
├── Dictionary Development Kit/  # (not in repo — download from Apple)
├── database.db                  # (not in repo — release asset)
├── CHANGELOG.md
├── LICENSE
└── README.md
```

See [`PROJECT_NOTES.txt`](PROJECT_NOTES.txt) for deeper notes on data
patterns, design decisions, and ideas for future improvements.

---

## Releasing a new version

For maintainers:

1. Bump `CFBundleShortVersionString` in
   `DehkhodaDictionary/DehkhodaInfo.plist`.
2. Add a section to `CHANGELOG.md`.
3. Rebuild the DMG and tag: `git tag v1.x.y && git push --tags`.
4. Create a GitHub release from the tag and attach:
   - `Dehkhoda Dictionary.dmg`
   - `database.db` (so the build is reproducible)

---

## License

Everything in this repository — the Python converter, CSS, Makefile, plist,
and the `database.db` distributed with releases — is released under the
[MIT License](LICENSE).

The lexicographic text of Dehkhoda's dictionary itself is the work of
Ali-Akbar Dehkhoda and is considered public domain in most jurisdictions.

Apple's Dictionary Development Kit is Apple's property and is governed by
Apple's own licensing terms — it is not redistributed here.

---

## Credits

- **Ali-Akbar Dehkhoda (۱۲۵۸–۱۳۳۴ ه‍.ش.)** — author of *لغت‌نامه دهخدا*.
- Packaging, converter, and styling by **Abbas Mousavi**.
