# Dunn File Renamer

**Let AI name your files.** A free, open-source Windows demo from HelloMirou Episode 03.

Dunn File Renamer is the first demonstration of Dunn, a planned platform for intelligent automation. This project focuses on one task. It reads the opening text of documents on your PC, suggests names and waits for your approval before renaming anything.

![Dunn showing editable French, Arabic and English suggestions for fictional PDFs](qa/preview/Review.png)

## Try the Episode 03 demo

1. On GitHub, open **Releases** and choose **Dunn-File-Renamer-0.9.0-beta.1-Windows-x64.zip** under Assets. Use **Extract All**. Open **Dunn** and read [START-HERE.txt](START-HERE.txt).
2. Use Windows x64 with **64-bit Python 3.12** from the Python Software Foundation, including Tk and pip. The [official Windows guide](https://docs.python.org/3.12/using/windows.html) explains installation. Use a standard installation location.
3. Double-click **Launch Dunn.bat**. Approve about 8.3 MB of Python libraries from PyPI. Dunn checks their hashes and stores them inside the extracted folder. No terminal commands are required. Minimize the terminal while Dunn runs.
4. In **Local AI setup**, open [Ollama for Windows](https://ollama.com/download/windows) if needed. Install and open Ollama, then choose **Check again**. Approve the Qwen2.5 1.5B download if missing. Allow about 8 GB free for initial setup. Ollama is approximately 2.1 GB and the model is about 986 MB.
5. Select **Test sample**. Look for a name describing a fictional garden budget. Select **Done**.

**If Windows blocks a file, stop and keep your security protections enabled.** This beta runs from source. It has no signed installer. See [Help](SUPPORT.md).

[Folder screen](qa/preview/Folder.png) · [AI setup](qa/preview/Setup.png) · [Sample result](qa/preview/Sample.png) · [History](qa/preview/History.png)

## Rename your first document

Use a new local folder with a **copy** of a non-sensitive TXT, DOCX or text-based PDF. Keep backups. Avoid network or cloud-synced folders.

1. Choose **Select folder**, verify the path and choose **Analyze folder**. Only the selected level is read.
2. Compare the names. Click a suggestion to edit it. The original extension stays fixed. Search and filter across pages of 50 files.
3. Check the files you want. **Select current page** adds eligible files on this page. **Select all matches** adds eligible matches across every page. **Deselect all** clears the entire selection. Filtering keeps earlier selections.
4. Choose **Approve & rename**. Verify the folder, total and hidden selections. Only confirm if you approve all checked names. Existing destinations are protected.
5. Check Results. Use **Review all files → Issues** for exceptions. To reverse the latest outstanding changes, open **History → Undo last batch**. Undo survives restart. It skips changed files and occupied names. An unresolved recent batch can block older ones.

## Before using the beta

- The interface is in English. The model can suggest names in other scripts. Check names for errors, especially dates, references and mixed-language text.
- Dunn uses up to 2,000 characters from the opening text. It reads up to five PDF pages, DOCX paragraphs and tables, or the first 32 KiB of UTF-8 or BOM-marked UTF-16 text. No OCR. Encrypted, unreadable and image-only documents may be skipped.
- Limits include 20 MiB per file, 20,000 folder entries, 1,500 PDF pages and DOCX limits of 2,000 entries, 50 MiB expanded and 8 MiB body XML. PDF and DOCX parser workers have a time limit and sampled memory limit. They are not a security sandbox.
- Reviews are temporary. Unapproved edits are lost on folder change or exit. A batch can partially succeed. Keep files in place and use the app's close button. Read [recovery guidance](SUPPORT.md).
- Local AI requires a trusted Ollama installation. Downloads require internet access. History stores paths and file metadata locally. Read [Privacy](PRIVACY.md), [known limitations](RELEASES.md) and [third-party notices](NOTICES.md).

## For contributors

The app is in `dunn/`. Run tests from a separate Python 3.12 development environment on Windows. The recommended user launcher has its own dependency folder.

~~~powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.\.venv\Scripts\python.exe -m pytest -q
~~~

Use only fictional data in tests and reports. See [validation notes](qa/VALIDATION.md). The public source is licensed under [MIT](LICENSE).
