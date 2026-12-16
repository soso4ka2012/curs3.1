
from ipfs_node.database import SessionLocal, Block, Manifest
from ipfs_node.utils import calculate_cid, split_file, assemble_file


class FileStorage:

    def save_block(self, data: bytes) -> str:
        cid = calculate_cid(data)

        with SessionLocal() as db:
            block = db.query(Block).filter(Block.cid == cid).first()

            if block is None:
                db.add(Block(cid=cid, data=data))
                db.commit()

        return cid

    def get_block(self, cid: str) -> bytes:
        with SessionLocal() as db:
            block = db.query(Block).filter(Block.cid == cid).first()

            if block is None:
                raise FileNotFoundError(cid)

            data = block.data

        if calculate_cid(data) != cid:
            raise ValueError("Ошибка проверки блока")

        return data


    def save_manifest(self, chunk_cids: list) -> str:
        import json

        manifest_data = json.dumps(
            chunk_cids,
            separators=(",", ":")
        ).encode("utf-8")

        cid = calculate_cid(manifest_data)

        with SessionLocal() as db:
            manifest = db.query(Manifest).filter(
                Manifest.cid == cid
            ).first()

            if manifest is None:
                manifest = Manifest(
                    cid=cid,
                    chunks=chunk_cids
                )
                db.add(manifest)
                db.commit()

        return cid


    def get_manifest(self, cid: str) -> list:
        with SessionLocal() as db:
            manifest = db.query(Manifest).filter(
                Manifest.cid == cid
            ).first()

            if manifest is None:
                raise FileNotFoundError(cid)

            chunks = manifest.chunks

        import json
        manifest_data = json.dumps(
            chunks,
            separators=(",", ":")
        ).encode("utf-8")

        if calculate_cid(manifest_data) != cid:
            raise ValueError("Ошибка проверки манифеста")

        return chunks

    def upload_file(self, data: bytes) -> str:
        chunks = split_file(data)
        chunk_cids = []

        for chunk in chunks:
            cid = self.save_block(chunk)
            chunk_cids.append(cid)

        return self.save_manifest(chunk_cids)

    def download_file(self, cid: str) -> bytes:
        chunk_cids = self.get_manifest(cid)
        chunks = []

        for chunk_cid in chunk_cids:
            chunks.append(self.get_block(chunk_cid))

        return assemble_file(chunks)
