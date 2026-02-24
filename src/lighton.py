import base64
import requests
import pypdfium2 as pdfium
import io
import time

ENDPOINT = "http://localhost:8000/v1/chat/completions"
MODEL = "lightonai/LightOnOCR-2-1B"

# Download PDF from arXiv
pdf_url = "https://arxiv.org/pdf/2412.13663"
pdf_data = requests.get(pdf_url).content

# Open PDF and convert first page to image
pdf = pdfium.PdfDocument(pdf_data)
text = ""
loop_start = time.perf_counter()
for page in pdf:
    # Render at 200 DPI (scale factor = 200/72 ≈ 2.77)
    pil_image = page.render(scale=2.77).to_pil()

    # Convert to base64
    buffer = io.BytesIO()
    pil_image.save(buffer, format="PNG")
    image_base64 = base64.b64encode(buffer.getvalue()).decode('utf-8')

    # Make request
    payload = {
        "model": MODEL,
        "messages": [{
            "role": "user",
            "content": [{
                "type": "image_url",
                "image_url": {"url": f"data:image/png;base64,{image_base64}"}
            }]
        }],
        "max_tokens": 4096,
        "temperature": 0.2,
        "top_p": 0.9,
    }

    response = requests.post(ENDPOINT, json=payload)
    text += response.json()['choices'][0]['message']['content']
loop_end = time.perf_counter()
print(f"Tempo total das iterações do for: {loop_end - loop_start:.2f} segundos")

with open("output.txt", "w") as f:
    f.write(text)
