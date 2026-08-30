"use client";

import { Suspense } from "react";
import { use } from "react";
import Link from "next/link";
import { useTranslations } from "next-intl";
import { AuthGuard } from "@/components/layout/AuthGuard";
import { RoleGuard } from "@/components/layout/RoleGuard";
import { AppShell } from "@/components/layout/AppShell";
import { TutorChatView } from "@/components/student/TutorChatView";
import { Spinner } from "@/components/ui/Spinner";

interface PageProps {
  params: Promise<{ problemId: string }>;
}

function ChatContent({ problemId }: { problemId: string }) {
  const t = useTranslations("student");
  return (
    <Suspense
      fallback={
        <div className="flex justify-center py-16">
          <Spinner label={t("chat_loading")} />
        </div>
      }
    >
      <TutorChatView problemId={problemId} />
    </Suspense>
  );
}

export default function StudentChatPage({ params }: PageProps) {
  const { problemId } = use(params);
  const t = useTranslations("student");

  return (
    <AuthGuard>
      <RoleGuard allowedRole="etudiant">
        <AppShell
          title={t("chat_title")}
          subtitle={
            <>
              <Link href="/student" className="text-indigo-700 hover:underline">
                {t("chat_back")}
              </Link>
            </>
          }
        >
          <ChatContent problemId={problemId} />
        </AppShell>
      </RoleGuard>
    </AuthGuard>
  );
}
