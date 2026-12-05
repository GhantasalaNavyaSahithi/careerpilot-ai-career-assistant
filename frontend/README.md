# CareerPilot Frontend (React + Vite)

## Run
```bash
cd frontend
cp .env.example .env     # set VITE_API_URL if the backend isn't on localhost:8000
npm install
npm run dev              # http://localhost:5173
```
Start the backend first (see `../backend/README.md`).

## Structure
```
src/
  pages/        Landing, Login, Register, Dashboard, ResumePage, Recommendations, JobSearch, Assistant, Profile
  components/   Navbar, Sidebar, Footer, Layout, JobCard, ResumeUpload, SkillBadge, SkillEditor,
                MatchScore, ChatInterface, LoadingSpinner, ErrorMessage
  services/     api.js (axios + auth token), index.js (auth, profile, resume, jobs, recommendations, assistant)
  context/      AuthContext (JWT stored in localStorage)
```
The only sample data is the card on the landing page, and it is labelled as a sample. All other screens use the API.
