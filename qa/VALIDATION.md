# Episode 03 demo validation

Only fictional documents were used. The Windows source suite passed 44 tests before release packaging. It covers review navigation, approvals, naming conflicts, interrupted rename and undo, restart recovery, blocked older batches, XML limits and simulated setup consent and retry.

The approved six-screen GUI was previously exercised with 847 fictional files. All 847 target hashes matched after renaming. All original paths and hashes matched after undo. That test predates the source beta launcher and DOCX dependency change. The current parser produced suggestions on ten long examples including two French and two Arabic text-layer PDFs. No general accuracy guarantee is implied.

The final CPU-only inference check processed 100 fictional documents in 63.78 seconds on an i5-12600HX with 7.7 GiB usable RAM. The laptop has an RTX 3050. Ollama reported zero model VRAM for every request. This does not establish performance on a low-end or physically GPU-free computer.

## Reproduce locally

Use a Windows x64 development environment as described in the README. Run the following from the repository root. The package test needs local Ollama with Qwen2.5 1.5B and internet access for the pinned Python libraries. It simulates installer consent in an isolated test, makes a fresh library download, checks repeat setup, opens a test GUI, exercises the parser worker and local sample, and verifies a fictional rename and undo after reopening the journal.

~~~powershell
.\.venv\Scripts\python.exe -m qa.package_beta
py -3.12 -I -S qa\beta.py release-output\Dunn-File-Renamer-0.9.0-beta.1-Windows-x64.zip
~~~

Use only a locally built, trusted archive for this test. It executes the launcher's setup code. There is no claim of a full clean-PC installation or independent usability study.
