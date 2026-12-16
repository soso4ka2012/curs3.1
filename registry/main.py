from fastapi import FastAPI

app = FastAPI(title="IPFS Registry")

nodes = []


@app.post("/register")
async def register_node(address: str):
    if address not in nodes:
        nodes.append(address)

    return {
        "message": "Node registered",
        "nodes": nodes
    }


@app.get("/nodes")
async def get_nodes():
    return {"nodes": nodes}
