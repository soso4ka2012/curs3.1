import os

import httpx
from fastapi import FastAPI, UploadFile, File, HTTPException, Request
from fastapi.responses import Response

from ipfs_node.storage import FileStorage
from ipfs_node.database import init_db
from contextlib import asynccontextmanager

registry_url = os.getenv("REGISTRY_URL")

async def register_node():
    node_address = os.getenv("NODE_ADDRESS")

    if registry_url and node_address:
        async with httpx.AsyncClient() as client:
            await client.post(
                f"{registry_url}/register",
                params={"address": node_address},
                timeout=10
            )

async def get_nodes():
    if not registry_url:
        return []

    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{registry_url}/nodes",
                timeout=10
            )
            response.raise_for_status()
            return response.json()["nodes"]

    except httpx.HTTPError:
        return []

@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    try:
        await register_node()
    except httpx.HTTPError:
        print("Не удалось подключиться к реестру")
    yield


app = FastAPI(title="IPFS Node", lifespan=lifespan)

storage = FileStorage()
registry_url = os.getenv("REGISTRY_URL")



@app.put("/files")
async def upload_file(file: UploadFile = File(...)):
    data = await file.read()

    cid = storage.upload_file(data)
    replicated = False

    node_address = os.getenv("NODE_ADDRESS")
    nodes = await get_nodes()

    async with httpx.AsyncClient() as client:
        for node in nodes:
            if node == node_address:
                continue

            try:
                response = await client.post(
                    f"{node}/replica/files",
                    content=data,
                    timeout=30
                )
                response.raise_for_status()
                replicated = True

            except httpx.HTTPError:
                continue

    return {
        "cid": cid,
        "replicated": replicated
    }



@app.post("/replica/files")
async def receive_replica(request: Request):
    """Принимает копию файла от другой ноды."""

    data = await request.body()
    cid = storage.upload_file(data)

    return {"cid": cid}


async def find_manifest(cid: str, nodes: list):
    node_address = os.getenv("NODE_ADDRESS")

    async with httpx.AsyncClient() as client:
        for node in nodes:
            if node == node_address:
                continue

            try:
                response = await client.get(
                    f"{node}/manifests/{cid}",
                    timeout=10
                )
                response.raise_for_status()

                chunks = response.json()["chunks"]

                if storage.save_manifest(chunks) != cid:
                    raise HTTPException(500, "Неверный манифест")

                return chunks

            except httpx.HTTPError:
                continue

    return None


async def find_block(cid: str, nodes: list):
    node_address = os.getenv("NODE_ADDRESS")

    async with httpx.AsyncClient() as client:
        for node in nodes:
            if node == node_address:
                continue

            try:
                response = await client.get(
                    f"{node}/blocks/{cid}",
                    timeout=10
                )
                response.raise_for_status()

                data = response.content

                if storage.save_block(data) != cid:
                    raise HTTPException(500, "Неверный блок")

                return data

            except httpx.HTTPError:
                continue

    return None


@app.get("/files/{cid}")
async def download_file(cid: str):
    nodes = await get_nodes()

    # Получаем манифест
    try:
        chunk_cids = storage.get_manifest(cid)
    except FileNotFoundError:
        chunk_cids = await find_manifest(cid, nodes)

    if chunk_cids is None:
        raise HTTPException(404, "Манифест не найден")

    # Получаем блоки
    chunks = []

    for chunk_cid in chunk_cids:
        try:
            chunk = storage.get_block(chunk_cid)
        except FileNotFoundError:
            chunk = await find_block(chunk_cid, nodes)

        if chunk is None:
            raise HTTPException(404, "Блок не найден")

        chunks.append(chunk)

    # Собираем файл
    return Response(
        content=b"".join(chunks),
        media_type="application/octet-stream"
    )


@app.get("/manifests/{cid}")
async def get_manifest(cid: str):
    try:
        chunk_cids = storage.get_manifest(cid)
    except FileNotFoundError:
        raise HTTPException(404, "Манифест не найден")

    return {"chunks": chunk_cids}


@app.get("/blocks/{cid}")
async def get_block(cid: str):
    try:
        data = storage.get_block(cid)
    except FileNotFoundError:
        raise HTTPException(404, "Блок не найден")
    except ValueError:
        raise HTTPException(500, "Ошибка проверки блока")

    return Response(
        content=data,
        media_type="application/octet-stream"
    )
