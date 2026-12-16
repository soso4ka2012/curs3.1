import os

import httpx
from fastapi import FastAPI, HTTPException

app = FastAPI(title="IPFS Uploader")

node_url = os.getenv("IPFS_NODE_URL", "http://localhost:8001")


@app.post("/generate-upload")
async def generate_upload():
    # Создаём текстовый файл
    content = "Это тестовый файл, созданный сервисом Uploader.\n"
    content += "Он будет загружен в распределённое хранилище IPFS.\n"

    file_data = content.encode("utf-8")

    try:
        async with httpx.AsyncClient() as client:
            response = await client.put(
                f"{node_url}/files",
                files={
                    "file": ("generated.txt", file_data, "text/plain")
                },
                timeout=30
            )
            response.raise_for_status()

        return {
            "message": "Файл успешно создан и загружен",
            "filename": "generated.txt",
            "size": len(file_data),
            "result": response.json()
        }

    except httpx.HTTPError:
        raise HTTPException(
            status_code=500,
            detail="Не удалось загрузить файл на IPFS-ноду"
        )
