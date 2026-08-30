"use client";

import { useTranslations } from "next-intl";
import { AuthGuard } from "@/components/layout/AuthGuard";
import { RoleGuard } from "@/components/layout/RoleGuard";
import { AppShell } from "@/components/layout/AppShell";
import { ProblemList } from "@/components/student/ProblemList";

export default function StudentPage() {
  const t = useTranslations("student");

  return (
    <AuthGuard>
      <RoleGuard allowedRole="etudiant">
        <AppShell title={t("page_title")} subtitle={t("page_subtitle")}>
          <ProblemList />
        </AppShell>
      </RoleGuard>
    </AuthGuard>
  );
}
