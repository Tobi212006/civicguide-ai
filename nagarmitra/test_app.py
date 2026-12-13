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
