# Licensing for the GitHub demo

Copyright © 2026 HelloMirou. Dunn File Renamer's source, scripts and project documentation are available under the [MIT license](LICENSE). Retain the copyright and permission notice when distributing copies. The included screenshots show this project with fictional data. The demo uses the existing Dunn visual identity.

## Runtime inventory

This release contains source and documentation. It does not ship third-party wheels, model weights, an interpreter, Windows runtime DLLs or a compiled installer. The launcher installs the following upstream distributions from PyPI after consent. The exact Windows wheel hashes are in [requirements-win.lock](requirements-win.lock). Each dependency retains its own terms and notices in the installed distribution metadata.

| Package | Version | License |
| --- | --- | --- |
| [CustomTkinter](https://pypi.org/project/customtkinter/5.2.2/) | 5.2.2 | MIT |
| [darkdetect](https://pypi.org/project/darkdetect/0.8.0/) | 0.8.0 | BSD 3-Clause |
| [defusedxml](https://pypi.org/project/defusedxml/0.7.1/) | 0.7.1 | PSF 2.0 |
| [packaging](https://pypi.org/project/packaging/26.4/) | 26.4 | Apache 2.0 or BSD |
| [Pillow](https://pypi.org/project/pillow/13.0.0/) | 13.0.0 | MIT-CMU and bundled codec notices |
| [psutil](https://pypi.org/project/psutil/7.2.2/) | 7.2.2 | BSD 3-Clause |
| [pypdf](https://pypi.org/project/pypdf/7.4.2/) | 7.4.2 | BSD 3-Clause |

Python and Tk are installed separately. The [Python license](https://docs.python.org/3.12/license.html) covers Python and contains additional component notices. Segoe UI comes from Windows. CustomTkinter's downloaded package contains fonts including Roboto under Apache 2.0. Pillow includes the licenses for its bundled libraries. This software is based in part on the work of the Independent JPEG Group. Portions are copyright © The FreeType Project (www.freetype.org). All rights reserved.

[Ollama](https://github.com/ollama/ollama/blob/main/LICENSE) and [Qwen2.5 1.5B](https://ollama.com/library/qwen2.5:1.5b) are obtained separately. The tested model manifest included Apache 2.0 terms. The development environment uses additional test tools including pytest, python-docx, lxml and ReportLab. Their binaries are not in this release.

This inventory applies only to this source distribution. Recheck notices and redistribution terms before bundling third-party software.
