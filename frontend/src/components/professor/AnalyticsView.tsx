"use client";

import { useEffect, useState } from "react";
import { getClassAnalytics } from "@/lib/api";
import { Card } from "@/components/ui/Card";
import { Spinner } from "@/components/ui/Spinner";
import { Alert } from "@/components/ui/Alert";
import { useTranslations } from "next-intl";

interface AnalyticsViewProps {
  problemId: string;
}

export default function AnalyticsView({ problemId }: AnalyticsViewProps) {
  const t = useTranslations("analytics");
  const [data, setData] = useState<any | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    async function fetchData() {
      setLoading(true);
      setError(null);
      try {
        const resp = await getClassAnalytics(problemId);
        setData(resp);
      } catch (err: any) {
        setError(err?.message || t("error_fetch"));
      } finally {
        setLoading(false);
      }
    }

    if (problemId) fetchData();
  }, [problemId]);

  if (loading) return <Spinner label={t("loading")} />;
  if (error) return <Alert variant="error">{error}</Alert>;
  if (!data) return null;

  const { synthese_generale, phases_problematiques = [], statistiques_brutes = {}, nb_copies_analysees = 0 } = data;

  if (nb_copies_analysees === 0) {
    return (
      <Card padding="lg">
        <h2 className="text-lg font-medium">{t("no_copies_title")}</h2>
        <p className="text-sm text-slate-600 mt-2">{t("no_copies_sub")}</p>
      </Card>
    );
  }

  const statsArray = Object.keys(statistiques_brutes).map((k) => ({
    key: k,
    nom: statistiques_brutes[k].nom ?? k,
    moyenne: statistiques_brutes[k].moyenne ?? 0,
  }));

  const maxMoyenne = Math.max(...statsArray.map((s) => s.moyenne), 10);

  return (
    <div className="space-y-6">
      <Card padding="lg">
        <h2 className="text-xl font-semibold">{t("summary_title")}</h2>
        <p className="mt-2 text-slate-700">{synthese_generale}</p>
        <p className="mt-3 text-sm text-slate-500">{t("copies_analyzed", { nb: nb_copies_analysees })}</p>
      </Card>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
        <Card padding="lg">
          <h3 className="text-lg font-medium">{t("attention_points")}</h3>
          <div className="mt-4 space-y-3">
            {phases_problematiques.map((p: any) => (
              <div key={p.phase} className="border rounded-md p-3">
                <div className="flex items-center justify-between">
                  <strong>{p.phase}</strong>
                  <div className="text-sm text-slate-600">Moyenne: {p.moyenne.toFixed(2)} • Échec: {Math.round(p.taux_echec_pct)}%</div>
                </div>
                <p className="mt-2 text-sm text-slate-700">{p.recommandation}</p>
              </div>
            ))}
          </div>
        </Card>

        <Card padding="lg">
          <h3 className="text-lg font-medium">{t("average_by_phase")}</h3>
          <div className="mt-4">
            <svg width="100%" height={Math.max(40 * statsArray.length, 120)} viewBox={`0 0 600 ${Math.max(40 * statsArray.length, 120)}`}>
              {statsArray.map((s, i) => {
                const barWidth = (s.moyenne / maxMoyenne) * 480;
                const y = i * 40 + 10;
                return (
                  <g key={s.key}>
                    <text x={0} y={y + 14} fontSize={12} fill="#0f172a">{s.nom}</text>
                    <rect x={150} y={y} width={barWidth} height={18} rx={4} fill="#6366f1" />
                    <text x={150 + barWidth + 8} y={y + 14} fontSize={12} fill="#0f172a">{s.moyenne.toFixed(2)}</text>
                  </g>
                );
              })}
            </svg>
          </div>
        </Card>
      </div>
    </div>
  );
}
