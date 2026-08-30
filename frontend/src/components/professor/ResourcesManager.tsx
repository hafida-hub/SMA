"use client";

import { useEffect, useState } from "react";
import { Card } from "@/components/ui/Card";
import { Input } from "@/components/ui/Input";
import { Textarea } from "@/components/ui/Textarea";
import { Select } from "@/components/ui/Select";
import { Button } from "@/components/ui/Button";
import { Badge } from "@/components/ui/Badge";
import { Alert } from "@/components/ui/Alert";
import { Spinner } from "@/components/ui/Spinner";
import {
  createResource,
  deleteResource,
  listResources,
  validateResource,
  ResourceItem,
} from "@/lib/api";

const RESOURCE_TYPES = [
  { value: "extrait_cours", label: "Extrait de cours" },
  { value: "resume_notebooklm", label: "Résumé NotebookLM" },
  { value: "exercice", label: "Exercice" },
];

export function ResourcesManager() {
  const [problemIdFilter, setProblemIdFilter] = useState<string>("");
  const [title, setTitle] = useState("");
  const [problemId, setProblemId] = useState("");
  const [type, setType] = useState(RESOURCE_TYPES[0].value);
  const [content, setContent] = useState("");

  const [resources, setResources] = useState<ResourceItem[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [success, setSuccess] = useState<string | null>(null);

  async function fetchResources() {
    setLoading(true);
    setError(null);
    try {
      const list = await listResources(problemIdFilter || undefined);
      setResources(list);
    } catch (err: any) {
      setError(err?.message || "Erreur lors du chargement des ressources.");
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    fetchResources();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  async function handleSubmit(e: React.FormEvent) {
    e.preventDefault();
    setError(null);
    setSuccess(null);
    try {
      const res = await createResource({
        problem_id: problemId || undefined,
        title,
        content_or_url: content,
        resource_type: type,
      });
      setSuccess(res.message || "Ressource créée.");
      setTitle("");
      setProblemId("");
      setContent("");
      fetchResources();
    } catch (err: any) {
      setError(err?.message || "Erreur lors de la création.");
    }
  }

  async function handleValidate(id: string) {
    setError(null);
    try {
      await validateResource(id);
      setSuccess("Ressource validée et indexée.");
      fetchResources();
    } catch (err: any) {
      setError(err?.message || "Erreur lors de la validation.");
    }
  }

  async function handleDelete(id: string) {
    setError(null);
    try {
      await deleteResource(id);
      setSuccess("Ressource supprimée.");
      fetchResources();
    } catch (err: any) {
      setError(err?.message || "Erreur lors de la suppression.");
    }
  }

  return (
    <div className="space-y-6">
      <Card padding="lg">
        <h2 className="text-lg font-semibold">Déposer une ressource pédagogique</h2>
        <p className="text-sm text-slate-600 mt-1">
          Les ressources déposées ne seront visibles par les étudiants qu'après
          validation.
        </p>

        {error && <Alert variant="error">{error}</Alert>}
        {success && <Alert variant="success">{success}</Alert>}

        <form onSubmit={handleSubmit} className="mt-4 space-y-3">
          <div className="grid grid-cols-3 gap-3">
            <Input
              placeholder="Problem ID (optionnel)"
              value={problemId}
              onChange={(e) => setProblemId(e.target.value)}
            />
            <Input
              placeholder="Titre"
              value={title}
              onChange={(e) => setTitle(e.target.value)}
            />
            <Select
              value={type}
              onChange={(e) => setType(e.target.value)}
              options={RESOURCE_TYPES}
            />
          </div>
          <Textarea
            placeholder="Contenu ou URL de la ressource"
            value={content}
            onChange={(e) => setContent(e.target.value)}
            rows={6}
          />
          <div className="flex gap-3">
            <Button type="submit">Déposer</Button>
            <Button variant="secondary" onClick={() => { setTitle(""); setProblemId(""); setContent(""); }}>Réinitialiser</Button>
          </div>
        </form>
      </Card>

      <Card padding="lg">
        <div className="flex items-center justify-between">
          <h2 className="text-lg font-semibold">Ressources existantes</h2>
          <div className="flex items-center gap-2">
            <Input
              placeholder="Filtrer par problem_id"
              value={problemIdFilter}
              onChange={(e) => setProblemIdFilter(e.target.value)}
            />
            <Button onClick={fetchResources}>Filtrer</Button>
          </div>
        </div>

        {loading ? (
          <div className="py-6 text-center">
            <Spinner label="Chargement..." />
          </div>
        ) : resources.length === 0 ? (
          <p className="mt-4 text-slate-600">Aucune ressource trouvée.</p>
        ) : (
          <div className="mt-4 space-y-3">
            {resources.map((r) => (
              <Card key={r.id} padding="md">
                <div className="flex items-start justify-between gap-4">
                  <div>
                    <h3 className="font-medium">{r.title}</h3>
                    <p className="text-sm text-slate-600 mt-1">{r.content_preview}</p>
                    <div className="mt-2 flex items-center gap-2">
                      <Badge variant={r.validated ? "success" : "default"}>
                        {r.validated ? "Validée" : "En attente"}
                      </Badge>
                      <span className="text-xs text-slate-500">{r.resource_type}</span>
                      {r.problem_id && <span className="text-xs text-slate-500">• {r.problem_id}</span>}
                    </div>
                  </div>
                  <div className="flex flex-col items-end gap-2">
                    {!r.validated && (
                      <Button onClick={() => handleValidate(r.id)}>Valider</Button>
                    )}
                    <Button variant="danger" onClick={() => handleDelete(r.id)}>Supprimer</Button>
                  </div>
                </div>
              </Card>
            ))}
          </div>
        )}
      </Card>
    </div>
  );
}

export default ResourcesManager;