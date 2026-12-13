from fastapi.testclient import TestClient
import app as module
def test_complaint(tmp_path,monkeypatch):
    monkeypatch.setattr(module,"DB",str(tmp_path/"test.db"))
    client=TestClient(module.app)
    assert client.get("/").status_code==200
    payload=dict(category="Roads",description="Synthetic road damage example",locality="Bhandup",latitude=19.14,longitude=72.94)
    response=client.post("/complaints",json=payload)
    assert response.status_code==201
    ref=response.json()["reference"]
    result=client.get("/complaints/"+ref).json()
    assert result["status"]=="Submitted"
    assert "description" not in result
    assert client.get("/statistics").json()["total"]==1
    assert client.get("/complaints/unknown").status_code==404
    assert client.post("/complaints",json=dict(payload,category="invalid")).status_code==422

def test_photo_evidence(tmp_path,monkeypatch):
    import base64, io, sqlite3
    from PIL import Image
    monkeypatch.setattr(module,"DB",str(tmp_path/"test.db"))
    client=TestClient(module.app)
    image=io.BytesIO()
    Image.new("RGB",(32,32),"red").save(image,format="PNG")
    payload=dict(category="Roads",description="Synthetic pothole example",locality="Bhandup",latitude=19.14,longitude=72.94)
    response=client.post("/complaints",json=dict(payload,photo=base64.b64encode(image.getvalue()).decode()))
    assert response.status_code==201
    ref=response.json()["reference"]
    assert response.json()["evidence_received"] is True
    tracking=client.get("/complaints/"+ref).json()
    assert tracking["evidence_received"] is True
    assert "photo" not in tracking and "jpeg" not in tracking
    with sqlite3.connect(module.DB) as db:
        stored=db.execute("SELECT jpeg FROM evidence WHERE reference=?",(ref,)).fetchone()[0]
    assert Image.open(io.BytesIO(stored)).format=="JPEG"
    assert client.post("/complaints",json=dict(payload,photo="not valid base64")).status_code==422
    assert client.post("/complaints",json=dict(payload,photo=base64.b64encode(b"not an image").decode())).status_code==422
    assert client.get("/statistics").json()["total"]==1
