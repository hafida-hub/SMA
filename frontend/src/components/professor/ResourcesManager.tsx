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
import { useTranslations } from "next-intl";

const RESOURCE_TYPES = [
  { value: "extrait_cours", labelKey: "resource_type_excerpt" },
  { value: "resume_notebooklm", labelKey: "resource_type_summary" },
  { value: "exercice", labelKey: "resource_type_exercise" },
];

export function ResourcesManager() {
  const t = useTranslations("resources");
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
      setError(err?.message || t("error_loading"));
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
      setSuccess(res.message || t("created_success"));
      setTitle("");
      setProblemId("");
      setContent("");
      fetchResources();
    } catch (err: any) {
      setError(err?.message || t("error_create"));
    }
  }

  async function handleValidate(id: string) {
    setError(null);
    try {
      await validateResource(id);
      setSuccess(t("validation_success"));
      fetchResources();
    } catch (err: any) {
      setError(err?.message || t("error_validate"));
    }
  }

  async function handleDelete(id: string) {
    setError(null);
    try {
      await deleteResource(id);
      setSuccess(t("delete_success"));
      fetchResources();
    } catch (err: any) {
      setError(err?.message || t("error_delete"));
    }
  }

  return (
    <div className="space-y-6">
      <Card padding="lg">
        <h2 className="text-lg font-semibold">{t("deposit_title")}</h2>
        <p className="text-sm text-slate-600 mt-1">{t("deposit_sub")}</p>

        {error && <Alert variant="error">{error}</Alert>}
        {success && <Alert variant="success">{success}</Alert>}

        <form onSubmit={handleSubmit} className="mt-4 space-y-3">
          <div className="grid grid-cols-3 gap-3">
            <Input
              placeholder={t("problem_id_placeholder")}
              value={problemId}
              onChange={(e) => setProblemId(e.target.value)}
            />
            <Input
              placeholder={t("title_placeholder")}
              value={title}
              onChange={(e) => setTitle(e.target.value)}
            />
            <Select
              value={type}
              onChange={(e) => setType(e.target.value)}
              options={RESOURCE_TYPES.map((rt) => ({ value: rt.value, label: t(rt.labelKey) }))}
            />
          </div>
          <Textarea
            placeholder={t("content_placeholder")}
            value={content}
            onChange={(e) => setContent(e.target.value)}
            rows={6}
          />
          <div className="flex gap-3">
            <Button type="submit">{t("submit")}</Button>
            <Button variant="secondary" onClick={() => { setTitle(""); setProblemId(""); setContent(""); }}>{t("reset")}</Button>
          </div>
        </form>
      </Card>

      <Card padding="lg">
        <div className="flex items-center justify-between">
          <h2 className="text-lg font-semibold">{t("existing_title")}</h2>
          <div className="flex items-center gap-2">
            <Input
              placeholder={t("filter_placeholder")}
              value={problemIdFilter}
              onChange={(e) => setProblemIdFilter(e.target.value)}
            />
            <Button onClick={fetchResources}>{t("filter")}</Button>
          </div>
        </div>

        {loading ? (
          <div className="py-6 text-center">
            <Spinner label={t("loading")} />
          </div>
        ) : resources.length === 0 ? (
          <p className="mt-4 text-slate-600">{t("no_found")}</p>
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
                        {r.validated ? t("validated") : t("pending")}
                      </Badge>
                      <span className="text-xs text-slate-500">{r.resource_type}</span>
                      {r.problem_id && <span className="text-xs text-slate-500">• {r.problem_id}</span>}
                    </div>
                  </div>
                  <div className="flex flex-col items-end gap-2">
                    {!r.validated && (
                      <Button onClick={() => handleValidate(r.id)}>{t("validate")}</Button>
                    )}
                    <Button variant="danger" onClick={() => handleDelete(r.id)}>{t("delete")}</Button>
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