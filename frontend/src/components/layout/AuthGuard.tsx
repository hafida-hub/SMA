"use client";

import { useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import { getAuthUser } from "@/lib/auth";
import { Spinner } from "@/components/ui/Spinner";
import { useTranslations } from "next-intl";

interface AuthGuardProps {
  children: React.ReactNode;
}

export function AuthGuard({ children }: AuthGuardProps) {
  const router = useRouter();
  const [isAuthorized, setIsAuthorized] = useState(false);
  const [isChecking, setIsChecking] = useState(true);
  const t = useTranslations("auth");

  useEffect(() => {
    const user = getAuthUser();
    if (!user) {
      router.replace("/login");
    } else {
      setIsAuthorized(true);
    }
    setIsChecking(false);
  }, [router]);

  if (isChecking) {
    return (
      <div className="flex min-h-[50vh] items-center justify-center">
        <Spinner label={t("checking_session")} />
      </div>
    );
  }

  if (!isAuthorized) return null;

  return <>{children}</>;
}
