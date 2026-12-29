# Help with Dunn File Renamer

| What you see | What to do |
| --- | --- |
| No app window | Extract the ZIP first. Open **Launch Dunn.bat** in the extracted folder. The launcher checks standard Python 3.12 locations for your account, Program Files and the WindowsApps alias. Custom installs and disabled aliases may not be detected. |
| Windows or your organization blocks a file | Stop. Keep all protections on. Do not unblock files, add antivirus exclusions or run as administrator. Ask the device administrator whether this demo is allowed. |
| Hash mismatch | Stop and report the release version. Never remove the hash check. |
| Setup stops during a download | Check the network, free space and folder permissions. Retry from a fresh extraction of the official release in a short local path. Avoid network and synced folders. |
| Local AI unavailable | Open Ollama from Start, then **Local AI setup → Check again**. Confirm that Qwen2.5 1.5B is available. Close memory-heavy apps before retrying **Test sample**. |
| Missing or inaccurate suggestion | Text may be scanned, locked, malformed, outside the opening excerpt or unsupported. Use the **Issues** filter. Review every proposed name, especially numbers. |
| Rename or undo fails | Close open documents. Check permissions, original folder and occupied names. Keep both files if a conflict exists. Dunn skips files that appear to have changed. |
| Interrupted batch | Reopen Dunn to reconcile History. Inspect the latest outstanding batch before retrying undo. Keep the original folder and journal in place. |

## Reporting an issue

Use the repository's Issues tab for ordinary bugs. Include the beta version, Windows version, step that failed and a fictional example. Remove private paths, usernames, document content and confidential filenames. Never upload your journal. For a security concern use GitHub's private vulnerability reporting option if enabled. Do not post sensitive details publicly.

## Removing the demo

Finish any needed undo first. Close Dunn. The extracted app folder contains the downloaded Python libraries. Keep your documents separate. Removing the app folder leaves Python, Ollama, its model and the local History journal in place. Read [Privacy](PRIVACY.md) before removing any journal data.
