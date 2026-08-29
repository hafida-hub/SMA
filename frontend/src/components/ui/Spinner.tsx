interface SpinnerProps {
  size?: "sm" | "md" | "lg";
  label?: string;
}

const sizeClasses = {
  sm: "h-5 w-5",
  md: "h-8 w-8",
  lg: "h-12 w-12",
};

export function Spinner({ size = "md", label }: SpinnerProps) {
  return (
    <div className="flex flex-col items-center gap-3">
      <div
        className={`animate-spin rounded-full border-2 border-indigo-200 border-t-indigo-700 ${sizeClasses[size]}`}
        role="status"
        aria-label={label ?? "Chargement"}
      />
      {label && <p className="text-sm text-slate-600">{label}</p>}
    </div>
  );
}
