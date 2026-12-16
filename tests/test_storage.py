
from ipfs_node.storage import FileStorage
from ipfs_node.database import init_db

init_db()

def test_save_and_get_block(tmp_path):
    storage = FileStorage()

    data = b"Hello, IPFS!"
    cid = storage.save_block(data)

    assert storage.get_block(cid) == data


def test_save_and_get_manifest(tmp_path):
    storage = FileStorage()

    chunk_cids = ["cid1", "cid2", "cid3"]
    cid = storage.save_manifest(chunk_cids)

    assert storage.get_manifest(cid) == chunk_cids


def test_missing_block(tmp_path):
    storage = FileStorage()

    try:
        storage.get_block("unknown")
        assert False, "Ожидалась ошибка FileNotFoundError"
    except FileNotFoundError:
        pass



def test_upload_and_download_file(tmp_path):
    storage = FileStorage()

    original = b"This is my IPFS file."

    cid = storage.upload_file(original)
    restored = storage.download_file(cid)

    assert restored == original
