export const API_BASE =
  process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";

export const WS_BASE =
  process.env.NEXT_PUBLIC_WS_URL ?? "ws://localhost:8000";

export const TOKEN_STORAGE_KEY = "sma_access_token";

export const ALLOWED_IMAGE_TYPES = [
  "image/jpeg",
  "image/jpg",
  "image/png",
  "image/webp",
];

export const MAX_IMAGE_SIZE_MB = 10;

export const STATIC_PROBLEMS = [
  {
    id: "ml-1",
    title: "Apprentissage supervisé vs non supervisé",
    statement:
      "Expliquer la différence entre apprentissage supervisé et non supervisé, avec un schéma illustratif.",
  },
  {
    id: "ml-2",
    title: "Overfitting et régularisation",
    statement:
      "Décrire le phénomène d'overfitting et proposer des stratégies de régularisation.",
  },
  {
    id: "stats-1",
    title: "Loi des grands nombres",
    statement:
      "Énoncer et interpréter la loi des grands nombres dans un contexte concret.",
  },
];

export const STATIC_COPIES = [
  {
    id: "copy-2024-001",
    student: "Étudiant A",
    problem: "ml-1",
    status: "pending" as const,
    date: "2024-03-15",
  },
  {
    id: "copy-2024-002",
    student: "Étudiant B",
    problem: "ml-2",
    status: "validated" as const,
    date: "2024-03-14",
    grade: 14.5,
  },
  {
    id: "copy-2024-003",
    student: "Étudiant C",
    problem: "stats-1",
    status: "pending" as const,
    date: "2024-03-16",
  },
];
