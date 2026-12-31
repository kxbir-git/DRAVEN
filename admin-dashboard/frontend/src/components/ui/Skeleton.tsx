import React from "react";

export const Skeleton: React.FC<{ className?: string }> = ({ className = "h-6 w-full" }) => (
  <div className={`shimmer rounded-lg ${className}`} />
);

export const CardSkeleton: React.FC<{ height?: string }> = ({ height = "h-40" }) => (
  <div className={`nexora-card p-5 ${height} flex flex-col justify-between`}>
    <Skeleton className="h-4 w-28" />
    <Skeleton className="h-8 w-40" />
    <Skeleton className="h-10 w-full" />
  </div>
);
