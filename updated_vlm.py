import fitz
import base64
from openai import OpenAI
import time
import httpx
import sys
import os
import csv

http_client = httpx.Client(verify=False)

client = OpenAI(
    base_url="base_url_code",
    api_key="api_key_code",
    http_client=http_client
)

def pdf_page_to_base64(page, zoom=2.0):
    """
    convert a single PDF page to a base64-encoded PNG image.
    zoom: scaling factor, 2.0 is equivalent to 144 DPI, which ensures good OCR accuracy.
          Increase to 3.0 if the text is very small.
    """
    mat = fitz.Matrix(zoom, zoom)
    pix = page.get_pixmap(matrix=mat)
    img_bytes = pix.tobytes("png")
    return base64.b64encode(img_bytes).decode('utf-8')

def ocr_single_image(base64_image, page_num):
    """
    Call the VLM to recognize text in a single image.
    Returns the recognized text and the time taken for the API call.
    """
    start_time = time.time()
    try:
        response = client.chat.completions.create(
            model="qwen3-v1:8b",
            messages=[
                {
                    "role": "user",
                    "content": [
                        {
                            "type": "text",
                            "text": "Recognize the text in the image and output in Markdown format."
                        },
                        {
                            "type": "image_url",
                            "image_url": {
                                "url": f"data:image/png;base64,{base64_image}"
                            }
                        }
                    ]
                }
            ]
        )
        elapsed_time = time.time() - start_time
        return response.choices[0].message.content, elapsed_time
    except Exception as e:
        # If failed, time is recorded as 0
        return f"[Page {page_num + 1} recognition failed :{str(e)}]", 0

def process_pdf(pdf_path):
    """
    Main workflow: process a single PDF file.
    Returns the final text, total PDF time, and a list of page times.
    """
    doc = fitz.open(pdf_path)
    total_pages = len(doc)
    print(f"Processing PDF, total {total_pages} pages(s)...")

    final_text = ""
    page_times = []
    
    pdf_start_time = time.time()

    for page_num in range(total_pages):
        print(f"Recognizing page {page_num+1}/{total_pages}, please wait...")

        page = doc.load_page(page_num)
        base64_img = pdf_page_to_base64(page, zoom=2.0)
        
        page_text, page_time = ocr_single_image(base64_img, page_num)
        page_times.append(page_time)
        
        final_text += f"\n\n ===== Page {page_num + 1} ====\n{page_text}"

    doc.close()
    pdf_total_time = time.time() - pdf_start_time
    print("Recognition complete!")
    
    return final_text, pdf_total_time, page_times

def find_all_pdfs(root_dir):
    """
    Recursively find all PDF files in the root directory.
    """
    pdf_files = []
    for dirpath, _, filenames in os.walk(root_dir):
        for filename in filenames:
            if filename.lower().endswith(".pdf"):
                pdf_files.append(os.path.join(dirpath, filename))
    return pdf_files

def main():
    # You can change the default path r"D:\your_root_folder" to your actual root folder
    root_dir = sys.argv[1] if len(sys.argv) > 1 else r"D:\your_root_folder"
    
    if not os.path.isdir(root_dir):
        print(f"Error: Directory '{root_dir}' does not exist.")
        return

    pdf_paths = find_all_pdfs(root_dir)
    print(f"Found {len(pdf_paths)} PDF file(s) in total.")

    if not pdf_paths:
        return

    # Prepare CSV log file
    csv_file = "time_log.csv"
    with open(csv_file, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["pdf_name", "page_num", "page_time", "pdf_total_time"])

    total_start_time = time.time()

    for pdf_path in pdf_paths:
        # Extract pdf name without extension
        pdf_basename = os.path.basename(pdf_path)
        pdf_name_without_ext = os.path.splitext(pdf_basename)[0]
        
        # Define output markdown filename
        output_file = f"output_{pdf_name_without_ext}.md"

        print(f"\n{'='*50}")
        print(f"Starting: {pdf_basename}")
        
        ocr_start_time = time.time()
        result_text, pdf_total_time, page_times = process_pdf(pdf_path)
        
        # Write to corresponding markdown file
        with open(output_file, "w", encoding="utf-8") as f:
            f.write(result_text)
        print(f"Result saved to {output_file}")

        # Write time data to CSV
        with open(csv_file, "a", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            for i, page_time in enumerate(page_times):
                writer.writerow([pdf_basename, i + 1, f"{page_time:.2f}", f"{pdf_total_time:.2f}"])

    total_elapsed_time = time.time() - total_start_time
    print(f"\n{'='*50}")
    print(f"All tasks completed! Total time usage: {total_elapsed_time:.2f}s")
    print(f"Time log saved to {csv_file}")

if __name__ == "__main__":
    main()