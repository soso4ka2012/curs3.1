
import subprocess
import httpx


NODE1 = "http://127.0.0.1:8011"
NODE2 = "http://127.0.0.1:8012"

content = b"Replication test: checking IPFS nodes."


# Загружаем файл на первую ноду
response = httpx.put(
    f"{NODE1}/files",
    files={"file": ("test.txt", content, "text/plain")}
)
response.raise_for_status()

cid = response.json()["cid"]
print("Файл загружен. CID:", cid)


# Останавливаем первую ноду
subprocess.run(
    ["docker", "compose", "stop", "node1"],
    check=True
)

try:
    # Скачиваем файл со второй ноды
    response = httpx.get(f"{NODE2}/files/{cid}")
    response.raise_for_status()

    downloaded = response.content

    # Сравниваем исходный и скачанный файлы
    if downloaded == content:
        print("УСПЕХ: файлы полностью совпадают!")
    else:
        raise Exception("Файлы отличаются!")

finally:
    # Запускаем первую ноду обратно
    subprocess.run(
        ["docker", "compose", "start", "node1"],
        check=True
    )
