# Privacy in Dunn File Renamer

## Your documents

Dunn lists the chosen folder and reads supported files locally. It sends an opening excerpt of up to 2,000 characters to Qwen2.5 1.5B through Ollama on your computer at `127.0.0.1:11434`. It also checks which models are installed. Dunn has no remote document API, account, telemetry or automatic crash reporting. Document text and model replies cannot execute commands. The sample uses a temporary fictional budget.

Use a trusted Ollama installation. Dunn relies on the service listening at that address. Other programs on your computer, including Ollama, may have their own logging or network behavior. Network shares and synchronized folders can transfer files independently of Dunn.

## Setup and internet access

- GitHub delivers the source download. Python is obtained separately.
- On first launch the Windows launcher asks permission to download seven version-pinned Python libraries from PyPI. It checks SHA-256 hashes before installation. Package servers receive normal connection details, such as IP address and package requests.
- With separate confirmation, the browser opens Ollama's official download page. If the model is missing, Dunn asks before requesting the download through Ollama. No document text is included in either request.
- These services have independent policies. See [GitHub](https://docs.github.com/en/site-policy/privacy-policies/github-general-privacy-statement), [Python Software Foundation](https://www.python.org/privacy/) and [Ollama](https://ollama.com/privacy).

## Local data and recovery

Unapproved review edits live in memory. Dunn keeps an unencrypted SQLite journal at `%LOCALAPPDATA%\HelloMirou\Dunn\history.sqlite`. It contains paths, names, operation state, timestamps where available and metadata for file identity. It has no separate document excerpt field. Suggested filenames can contain sensitive words from documents.

The journal remains until removed, including after you remove the extracted release. It is shared across launches under the same Windows account. Keep your Windows account protected. Never remove or move the journal while Dunn is open or recovery is pending. Removing it permanently loses undo and recovery records. Python, Ollama and model files are independent of the demo.

Do not include personal documents, journal files or identifiable screenshots in support requests. See [Help](SUPPORT.md).
