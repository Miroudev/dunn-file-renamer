# Dunn File Renamer 0.9.0-beta.1 · Episode 03

The first open-source demo of Dunn by HelloMirou. Try local AI filename suggestions, review them side by side, and approve a batch only when you are ready.

**Download** the Windows x64 ZIP under Assets, extract it and open [START-HERE.txt](START-HERE.txt). You need 64-bit Python 3.12. Double-click **Launch Dunn.bat**. Initial setup needs internet access for missing libraries, Ollama and Qwen2.5 1.5B. No paid API, subscription or account is required by Dunn.

This beta is a source release. The matching SHA-256 file helps detect a damaged download. It is not a publisher signature. If a security control blocks the app, stop and leave the control enabled.

## Known limitations

- Windows x64 only. Clean Windows setup without Python or Ollama, Python app aliases, independent beginner testing and a physically GPU-free machine remain unverified. CPU-only inference was exercised on a laptop that also has a GPU.
- No OCR or recursive folder traversal. Scans, locked files and unsupported formats may be skipped. A short opening excerpt may miss the subject. Always review names.
- Selection includes previously checked files hidden by a filter. Verify the count before approval. History applies to the latest outstanding batch. Changed files or occupied destinations can prevent undo. Keep backups.
- Local History retains paths and filenames. Use fictional copies when trying the demo. See [Privacy](PRIVACY.md).
- This is an early demonstration of one automation. It does not include the planned wider Dunn platform.

See [screenshots and instructions](README.md), [troubleshooting](SUPPORT.md), [validation](qa/VALIDATION.md) and [licensing](NOTICES.md).
