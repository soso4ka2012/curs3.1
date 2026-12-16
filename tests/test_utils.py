
from ipfs_node.utils import (
    calculate_cid,
    split_file,
    assemble_file,
)


def test_calculate_cid():
    cid1 = calculate_cid(b"hello")
    cid2 = calculate_cid(b"hello")
    cid3 = calculate_cid(b"world")

    assert cid1 == cid2
    assert cid1 != cid3


def test_split_and_assemble():
    original = b"Hello, IPFS!"

    chunks = split_file(original)
    restored = assemble_file(chunks)

    assert restored == original


def test_empty_file():
    chunks = split_file(b"")

    assert chunks == [b""]
    assert assemble_file(chunks) == b""