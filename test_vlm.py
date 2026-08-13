import fitz
import base64
from openai import OpenAI
import time
import httpx
import sys

http_client = httpx.Client(verify = False)

client = OpenAI(
    base_url = "base_url_code",
    api_key = "api_key_code",
    http_client = http_client
)

def pdf_page_to_base64(page, zoom=2.0):
    """
    convert a single PDF page to a base64-encoded PNG image.
    zoom: scaling factor, 2.0 is equivalent to 144 DPI, which ensures good OCR accuracy.
          Increase to 3.0 if the text is very small.
    """
    
    mat = fitz.Matrix(zoom,zoom)
    pix = page.get_pixmap(matrix=mat)
    
    img_bytes = pix.tobytes("png")
    return base64.b64encode(img_bytes).decode('utf-8')

def ocr_single_image(base64_image, page_num):
    """
    Call the VLM to recognize text in a single image.
    """
    try:
        response = client.chat.completions.create(
            model = "qwen3-v1:8b",
            messages = [
                {
                    "role":"user",
                    "content":[
                        {
                            "type":"text",
                            "text":"Recognize the text in the image and output in Markdown format."
                        },
                        {
                            "type":"image_url",
                            "image_url":{
                                "url":f"data:image/png;base64,{base64_image}"
                            }
                        }
                    ]
                }
            ]
        )
        return response.choices[0].message.content
    except Exception as e:
        return f"[Page {page_num +1} recognition failed :{str(e)}]"
    
def process_pdf(pdf_path):
    """
    Main workflow: process the entire PDF file.
    """
    
    doc = fitz.open(pdf_path)
    total_pages = len(doc)
    print(f"Processing PDF, total {total_pages} pages(s)...")
    
    final_text = ""
    
    for page_num in range(total_pages):
        print(f"Recognizing page {page_num+1}/{total_pages}, please wait...")
        
        page = doc.load_page(page_num)
        
        base64_img = pdf_page_to_base64(page, zoom=2.0)
        
        page_text = ocr_single_image(base64_img, page_num)
        
        final_text += f"\n\n ===== Page {page_num +1} ====\n{page_text}"
        
    doc.close()
    print("Recognition complete!")
    return final_text
    
def main():
    pdf_path = sys.argv[1] if len(sys.argv) > 1 else r"name.pdf"
    
    ocr_start_time = time.time()
    result_text = process_pdf(pdf_path)
    ocr_elapsed_time = time.time() - ocr_start_time
    print(f" OCR Total time usage: {ocr_elapsed_time:.2f}s")
    
    print("\n"+"="*50)
    print(result_text)
    
    output_file = "test_output.md"
    with open(output_file,"w",encoding="utf-8") as f:
        f.write(result_text)
    print(f"Result saved to {output_file}")
    
if __name__ == "__main__":
    main()