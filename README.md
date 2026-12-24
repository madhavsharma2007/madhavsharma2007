<p align="center">
  <img src="./assets/iso-hero.svg" alt="Isometric 3D scene: Madhav Sharma, AgentForge, stack and contact slabs under a rotating cube." width="100%" />
</p>

<p align="center">
  <a href="mailto:madhavsharma28812@gmail.com"><img alt="Email" src="https://img.shields.io/badge/Email-30363d?style=for-the-badge&logo=gmail&logoColor=white" /></a>
  <a href="https://www.linkedin.com/in/madhav-sharma-61468b39b"><img alt="LinkedIn" src="https://img.shields.io/badge/LinkedIn-0A66C2?style=for-the-badge&logo=linkedin&logoColor=white" /></a>
  <a href="https://portfolio-weld-kappa-56.vercel.app"><img alt="Portfolio" src="https://img.shields.io/badge/Portfolio-30363d?style=for-the-badge&logo=vercel&logoColor=white" /></a>
  <a href="https://agent-forge-navy-six.vercel.app"><img alt="AgentForge live" src="https://img.shields.io/badge/AgentForge-live-3fb950?style=for-the-badge&logo=vercel&logoColor=white" /></a>
</p>

## Status

<p align="center">
  <img src="./assets/racks.svg" alt="Isometric server racks: AgentForge and Portfolio operational, AI Support Bot in progress." width="100%" />
</p>

Live checks against my deployments, run by the badge service every time this page loads.

| Service | Status | Link |
|---|---|---|
| AgentForge | <img alt="AgentForge status" src="https://img.shields.io/website?url=https%3A%2F%2Fagent-forge-navy-six.vercel.app&label=&up_message=operational&down_message=down&up_color=3fb950&down_color=f85149&style=flat-square" /> | [agent-forge-navy-six.vercel.app](https://agent-forge-navy-six.vercel.app) |
| Portfolio | <img alt="Portfolio status" src="https://img.shields.io/website?url=https%3A%2F%2Fportfolio-weld-kappa-56.vercel.app&label=&up_message=operational&down_message=down&up_color=3fb950&down_color=f85149&style=flat-square" /> | [portfolio-weld-kappa-56.vercel.app](https://portfolio-weld-kappa-56.vercel.app) |

## Activity & Contributions

<!--COUNTERS:START-->
| Contributions (last year) | Current streak | Longest streak | Active days |
|:--:|:--:|:--:|:--:|
| **251** | **11 days**<br/><sub>14 Dec – 24 Dec</sub> | **11 days**<br/><sub>14 Dec – 24 Dec</sub> | **47** |

| Pull requests | Commits | Issues | Reviews |
|:--:|:--:|:--:|:--:|
| **16**<br/><sub>7% · all-time: 16</sub> | **224**<br/><sub>93%</sub> | **1**<br/><sub>0.4% · all-time: 1</sub> | **0**<br/><sub>0%</sub> |
<!--COUNTERS:END-->

<p align="center">
  <img src="./assets/activity-graph.svg" alt="GitHub activity breakdown and radar graph showing commits, pull requests, issues, and code reviews." width="100%" />
</p>

<p align="center"><sub>Auto-updated every 3 hours via GitHub Actions · Last synced: <!--UPDATED:START-->
24 Dec 2026, 10:00 UTC
<!--UPDATED:END--></sub></p>

## Madhav API · v1

Everything about me, documented like an API. Base URL: `github.com/madhavsharma2007`

### `GET` /about

```json
{
  "name": "Madhav Sharma",
  "role": "Software & Product Engineer",
  "education": { "degree": "B.Tech CSE", "college": "Kalvium x LPU", "batch": "2026-2030" },
  "location": "Jalandhar, Punjab, India",
  "status": "open to internships and collaborations"
}
```

### `GET` /skills

```json
{
  "languages": ["Java", "Python", "JavaScript", "TypeScript"],
  "frontend":  ["React", "Next.js 14", "HTML", "CSS"],
  "backend":   ["Firebase Auth", "Supabase"],
  "data":      ["Postgres", "pgvector"],
  "ai":        ["Gemini API", "RAG pipelines", "AI agents"],
  "tooling":   ["Git", "GitHub", "Vercel", "VS Code"],
  "fundamentals": "DSA in Java and Python, daily"
}
```

### `GET` /projects

```json
[
  { "id": "agentforge",    "status": "live",     "href": "/projects/agentforge" },
  { "id": "rescueroute",   "status": "shipped",  "href": "/projects/rescueroute" },
  { "id": "vidhya-sarthi", "status": "shipped",  "href": "/projects/vidhya-sarthi" },
  { "id": "portfolio",     "status": "live",     "href": "/projects/portfolio" }
]
```

### `GET` /projects/agentforge

```json
{
  "id": "agentforge",
  "summary": "Build AI agents that answer from your own documents.",
  "status": "live",
  "url": "https://agent-forge-navy-six.vercel.app",
  "stack": ["Next.js 14", "Firebase Auth", "Supabase pgvector", "Gemini"],
  "features": [
    "Master AI that creates, configures and deploys agents",
    "Per-agent PDF knowledge base with RAG",
    "Dashboard and chat playground",
    "Customizable name, system prompt, personality and avatar"
  ]
}
```

```mermaid
flowchart LR
  A["PDF upload"] --> B["Extract + chunk"] --> C["Embed"] --> D[("pgvector")]
  Q["User question"] --> E["Embed query"] --> D
  D -->|"top-k chunks"| G["Gemini"] --> R["Grounded answer"]
```

### `GET` /projects/rescueroute

```json
{
  "id": "rescueroute",
  "summary": "Surplus food rescue for Delhi NCR. NGOs are matched to donors by distance and shelf life; volunteers are assigned and multi-pickup routes planned.",
  "stack": ["TypeScript", "React", "Firebase"],
  "source": "https://github.com/madhavsharma2007/-RescueRoute"
}
```

### `GET` /projects/vidhya-sarthi

```json
{
  "id": "vidhya-sarthi",
  "summary": "Study notes app with folders, favorites, search, activity tracking, JSON backups, Gemini assistance and optional Google sign-in.",
  "stack": ["JavaScript", "Firebase", "Gemini"],
  "source": "https://github.com/madhavsharma2007/vidhya-sarthi"
}
```

### `GET` /projects/portfolio

```json
{
  "id": "portfolio",
  "summary": "Personal website.",
  "stack": ["TypeScript", "Vercel"],
  "url": "https://portfolio-weld-kappa-56.vercel.app",
  "source": "https://github.com/madhavsharma2007/Portfolio"
}
```

### `GET` /practice/dsa

```json
{
  "summary": "Data structures and algorithms, committed regularly.",
  "languages": ["Python", "Java"],
  "source": "https://github.com/madhavsharma2007/DSA-PRACTICE"
}
```

### `GET` /roadmap

```yaml
now:   [AI Support Bot Builder, Pharmacy Management System, Daily DSA]
next:  [React and Next.js in depth, Deploying full apps, School Library App]
later: [Swift and iOS, More AI-powered products, Open source contributions]
```

### `POST` /hire

```http
POST /hire
Content-Type: application/json

{ "role": "Software engineering intern", "message": "Let's work together" }
```

```json
HTTP/1.1 200 OK

{ "status": "accepted", "contact": "madhavsharma28812@gmail.com" }
```

<p align="center">
  <a href="mailto:madhavsharma28812@gmail.com?subject=Let%27s%20work%20together"><img alt="Send request" src="https://img.shields.io/badge/Send_request-POST_%2Fhire-2da44e?style=for-the-badge&logo=gmail&logoColor=white" /></a>
  <a href="https://www.linkedin.com/in/madhav-sharma-61468b39b"><img alt="Connect on LinkedIn" src="https://img.shields.io/badge/Connect-LinkedIn-0A66C2?style=for-the-badge&logo=linkedin&logoColor=white" /></a>
</p>

<p align="center"><sub>Madhav API v1 · madhavsharma28812@gmail.com</sub></p>
