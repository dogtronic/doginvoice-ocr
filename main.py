from fastapi import FastAPI, UploadFile
from doctr.io import DocumentFile
from doctr.models import ocr_predictor

app = FastAPI()
model = None


@app.on_event("startup")
async def load_model():
    global model
    model = ocr_predictor(pretrained=True)


@app.get("/health")
async def health():
    return {"status": "ok"}


@app.post("/ocr_image")
async def ocr_image(file: UploadFile):
    try:
        content = await file.read()
        doc = DocumentFile.from_images([content])
        result = model(doc)
        return result.export()
    except Exception as e:
        return {"error": str(e)}


@app.post("/ocr_pdf")
async def ocr_pdf(file: UploadFile):
    try:
        content = await file.read()
        doc = DocumentFile.from_pdf(content)
        result = model(doc)
        return result.export()
    except Exception as e:
        return {"error": str(e)}


@app.post("/ocr_text")
async def ocr_text(file: UploadFile):
    try:
        content = await file.read()

        # wybór formatu na podstawie rozszerzenia
        if file.filename.lower().endswith(".pdf"):
            doc = DocumentFile.from_pdf(content)
        else:
            doc = DocumentFile.from_images([content])

        result = model(doc)

        # scalanie do czystego tekstu
        text_output = []
        for page in result.pages:
            for block in page.blocks:
                for line in block.lines:
                    line_text = " ".join([word.value for word in line.words])
                    text_output.append(line_text)

        return {"text": "\n".join(text_output)}

    except Exception as e:
        return {"error": str(e)}

@app.post("/ocr_blocks")
async def ocr_blocks(file: UploadFile):
    try:
        content = await file.read()

        # rozpoznanie formatu
        if file.filename.lower().endswith(".pdf"):
            doc = DocumentFile.from_pdf(content)
        else:
            doc = DocumentFile.from_images([content])

        result = model(doc)

        blocks_output = []
        for page_idx, page in enumerate(result.pages, start=1):
            for block_idx, block in enumerate(page.blocks, start=1):
                block_text = []
                for line in block.lines:
                    line_text = " ".join([word.value for word in line.words])
                    block_text.append(line_text)

                blocks_output.append({
                    "page": page_idx,
                    "block": block_idx,
                    "text": "\n".join(block_text),
                    "bbox": block.geometry  # [x_min, y_min, x_max, y_max] w normalizowanych współrzędnych 0–1
                })

        return {"blocks": blocks_output}

    except Exception as e:
        return {"error": str(e)}

from fastapi.responses import HTMLResponse

@app.post("/ocr_blocks_html", response_class=HTMLResponse)
async def ocr_blocks_html(file: UploadFile):
    try:
        content = await file.read()

        # rozpoznanie formatu
        if file.filename.lower().endswith(".pdf"):
            doc = DocumentFile.from_pdf(content)
        else:
            doc = DocumentFile.from_images([content])

        result = model(doc)

        # budujemy HTML z blokami
        html_parts = [
            "<html><head><style>",
            "body { font-family: Arial, sans-serif; padding: 20px; }",
            ".page { margin-bottom: 40px; border: 1px solid #ccc; padding: 10px; }",
            ".block { margin: 10px 0; padding: 8px; border-left: 4px solid #007BFF; background: #f9f9f9; }",
            ".bbox { color: #555; font-size: 0.8em; }",
            "</style></head><body>"
        ]

        for page_idx, page in enumerate(result.pages, start=1):
            html_parts.append(f"<div class='page'><h2>Strona {page_idx}</h2>")
            for block_idx, block in enumerate(page.blocks, start=1):
                block_text = []
                for line in block.lines:
                    line_text = " ".join([word.value for word in line.words])
                    block_text.append(line_text)

                text = "<br>".join(block_text)
                bbox = block.geometry
                html_parts.append(
                    f"<div class='block'>"
                    f"<div><b>Blok {block_idx}</b></div>"
                    f"<div>{text}</div>"
                    f"<div class='bbox'>BBox: {bbox}</div>"
                    f"</div>"
                )
            html_parts.append("</div>")  # zamykamy stronę

        html_parts.append("</body></html>")
        return "\n".join(html_parts)

    except Exception as e:
        return HTMLResponse(content=f"<html><body><h3>Błąd: {str(e)}</h3></body></html>", status_code=500)

@app.post("/ocr_lines_html", response_class=HTMLResponse)
async def ocr_lines_html(file: UploadFile):
    try:
        content = await file.read()

        # rozpoznanie formatu
        if file.filename.lower().endswith(".pdf"):
            doc = DocumentFile.from_pdf(content)
        else:
            doc = DocumentFile.from_images([content])

        result = model(doc)

        # budujemy HTML z liniami
        html_parts = [
            "<html><head><style>",
            "body { font-family: Arial, sans-serif; padding: 20px; }",
            ".page { margin-bottom: 40px; border: 1px solid #ccc; padding: 10px; }",
            ".line { margin: 6px 0; padding: 4px 8px; border-left: 3px solid #28a745; background: #fdfdfd; }",
            ".bbox { color: #555; font-size: 0.8em; }",
            "</style></head><body>"
        ]

        for page_idx, page in enumerate(result.pages, start=1):
            html_parts.append(f"<div class='page'><h2>Strona {page_idx}</h2>")
            for block in page.blocks:
                for line_idx, line in enumerate(block.lines, start=1):
                    line_text = " ".join([word.value for word in line.words])
                    bbox = line.geometry
                    html_parts.append(
                        f"<div class='line'>"
                        f"<div><b>Linia {line_idx}</b>: {line_text}</div>"
                        f"<div class='bbox'>BBox: {bbox}</div>"
                        f"</div>"
                    )
            html_parts.append("</div>")  # zamykamy stronę

        html_parts.append("</body></html>")
        return "\n".join(html_parts)

    except Exception as e:
        return HTMLResponse(content=f"<html><body><h3>Błąd: {str(e)}</h3></body></html>", status_code=500)
@app.post("/ocr_lines")
async def ocr_lines(file: UploadFile):
    try:
        content = await file.read()

        # rozpoznanie formatu
        if file.filename.lower().endswith(".pdf"):
            doc = DocumentFile.from_pdf(content)
        else:
            doc = DocumentFile.from_images([content])

        result = model(doc)

        lines_output = []
        for page_idx, page in enumerate(result.pages, start=1):
            for block in page.blocks:
                for line_idx, line in enumerate(block.lines, start=1):
                    line_text = " ".join([word.value for word in line.words])
                    bbox = line.geometry
                    lines_output.append({                  
                      
                        "text": line_text,                
                    })

        return {"lines": lines_output}

    except Exception as e:
        return {"error": str(e)}
