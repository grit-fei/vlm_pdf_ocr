# VLM-PDF-OCR

### What does this do?
Traditional OCR tools often choke on complex layouts, tables, or equations, leaving you with a messy pile of text and broken formatting.

This project takes a different route: **it turns PDF pages into images and asks a Vision Language Model (VLM) to "read" the image and write out well-formatted Markdown.** Since the AI actually understands the visual layout, it handles tables, formulas, and weird formatting much better than rigid, old-school OCR engines.

### ✨ Features
- 🤖 **AI over traditional OCR**: Uses a VLM to understand and extract text, keeping layouts intact.
- 📂 **Deep folder traversal**: Automatically digs through nested subfolders to find all PDFs. No need to manually extract them.
- ⏱️ **Detailed time tracking**: Logs the time taken for every single page and the total time per PDF into a `time_log.csv` file.
- 📝 **Matched output naming**: Generates an `output_{pdf_name}.md` for each PDF, keeping input and output names consistent.
- 🔌 **OpenAI API compatible**: Works out of the box with local servers like Ollama, vLLM, or LM Studio.

### 🛠️ Setup

1. Clone the repo:
   ```bash
   git clone <your-repo-url>
   cd <your-repo-folder>
2.Install dependencies:
   ```bash
   pip install -r requirements.txt
3.Configure your model:
Open test_vlm.py and update the client settings with your local server URL and API key:
   ```python
   client = OpenAI(
    base_url="your_api_url",
    api_key="your_api_key",
    http_client=http_client
    )
Also, change the model name if you aren't using qwen3-v1:8b
4.📄 Output
(1)Markdown files: Named output_{pdf_name}.md, containing the recognized text divided by page.
(2)time_log.csv: A log file with four columns: PDF name, page number, page processing time (seconds), and total PDF processing time (seconds). (If a page fails, its time is recorded as 0).