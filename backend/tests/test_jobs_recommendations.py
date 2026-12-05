def test_job_crud_and_filters(auth_client):
    r = auth_client.post("/api/jobs", json={
        "title": "Python Developer", "company": "Acme", "location": "Hyderabad", "job_type": "internship",
        "description": "Build APIs with Python, FastAPI and PostgreSQL.", "skills": ["Python", "FastAPI"],
    })
    assert r.status_code == 201
    assert auth_client.get("/api/jobs", params={"q": "python"}).json()["total"] == 1
    assert auth_client.get("/api/jobs", params={"location": "chennai"}).json()["total"] == 0
    assert auth_client.get("/api/jobs", params={"skills": ["fastapi"]}).json()["total"] == 1
    job_id = r.json()["id"]
    assert auth_client.post(f"/api/jobs/{job_id}/save").json() == {"saved": True}


def test_recommendations_use_skill_overlap(auth_client):
    auth_client.put("/api/users/me", json={"skills": ["python", "sql"]})
    auth_client.post("/api/jobs", json={"title": "Backend Intern", "company": "A", "description": "Python and SQL work.", "skills": ["python", "sql", "docker"]})
    auth_client.post("/api/jobs", json={"title": "Designer", "company": "B", "description": "Design interfaces in Figma.", "skills": ["figma"]})
    recs = auth_client.get("/api/recommendations").json()
    assert recs[0]["job"]["title"] == "Backend Intern"
    assert recs[0]["matched_skills"] == ["python", "sql"]
    assert recs[0]["missing_skills"] == ["docker"]
    assert recs[1]["score"] == 0


def test_assistant_503_without_key(auth_client):
    r = auth_client.post("/api/assistant/chat", json={"message": "hi"})
    assert r.status_code == 503


def test_resume_rejects_non_pdf(auth_client):
    r = auth_client.post("/api/resumes", files={"file": ("cv.txt", b"hello", "text/plain")})
    assert r.status_code == 422
