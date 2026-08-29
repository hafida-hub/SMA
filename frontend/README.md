# SMA Tuteur — Frontend

Interface web React/Next.js pour le système multi-agents pédagogique.

## Stack

- **Next.js 16** (App Router)
- **TypeScript**
- **Tailwind CSS**
- **WebSocket natif** (compatible FastAPI)

## Démarrage

```bash
cd frontend
cp .env.local.example .env.local
npm install
npm run dev
```

L'application démarre sur [http://localhost:3000](http://localhost:3000).
Le backend FastAPI doit tourner sur [http://localhost:8000](http://localhost:8000).

## Architecture

```
src/
├── app/                    # Pages Next.js (routes)
│   ├── login/
│   ├── register/
│   ├── student/
│   │   └── chat/[problemId]/
│   └── professor/
│       ├── dashboard/
│       └── correction/
│           ├── new/
│           └── [copyId]/
├── components/
│   ├── ui/                 # Composants génériques (Button, Input, Card…)
│   ├── layout/             # AuthGuard, RoleGuard, AppShell
│   ├── auth/               # Formulaires login/register
│   ├── student/            # Chat tuteur, vision confirmation
│   └── professor/          # Dashboard, correction HITL
├── hooks/
│   ├── useAuth.ts          # Authentification JWT
│   ├── useImageUpload.ts   # Upload multipart /upload
│   ├── useTutorSocket.ts   # WebSocket ws/tutor/{problem_id}
│   └── useCorrectionSocket.ts  # WebSocket ws/correction/{copy_id}
├── lib/
│   ├── api.ts              # REST (auth, upload)
│   ├── auth.ts             # Stockage/decodage JWT
│   ├── websocket.ts        # Utilitaires WebSocket
│   └── constants.ts
└── types/
    ├── auth.ts
    ├── tutor.ts
    └── correction.ts
```

## Hooks WebSocket

### `useTutorSocket(problemId)`

Gère le cycle complet du chat tuteur :
- Connexion + envoi du premier message (`problem_statement`, `message`, `uploaded_image`)
- Gestion des interrupts `vision_confirmation` et `student_reply`
- États : `idle` → `connecting` → `waiting` → `chatting` / `vision_confirmation` → `resolved`

### `useCorrectionSocket(copyId)`

Gère le pipeline de correction professeur :
- Connexion + envoi du payload initial (image OCR, texte, énoncé)
- Attente du traitement (10-20 s)
- Affichage de l'interrupt `professor_validation`
- Validation ou ajustement des scores (`phase_1` à `phase_7`)

## Pages

| Route | Rôle | Description |
|-------|------|-------------|
| `/login` | Public | Connexion |
| `/register` | Public | Inscription avec sélecteur de rôle |
| `/student` | Étudiant | Liste des problèmes |
| `/student/chat/[problemId]` | Étudiant | Interface chat tuteur |
| `/professor/dashboard` | Professeur | Liste des copies |
| `/professor/correction/new` | Professeur | Dépôt de copie |
| `/professor/correction/[copyId]` | Professeur | Résultat et validation |

## Variables d'environnement

```
NEXT_PUBLIC_API_URL=http://localhost:8000
NEXT_PUBLIC_WS_URL=ws://localhost:8000
```
