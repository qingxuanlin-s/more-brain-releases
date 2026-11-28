import React, { useInsertionEffect } from "react";
import loadingStyles from "./loading-state.css?inline";

const LOADING_STYLE_ID = "mr-loading-state-styles";

function ensureLoadingStyles(): void {
  if (typeof document === "undefined" || document.getElementById(LOADING_STYLE_ID)) return;
  const style = document.createElement("style");
  style.id = LOADING_STYLE_ID;
  style.textContent = loadingStyles;
  document.head.appendChild(style);
}

export type LoadingVariant = "surface" | "block" | "pill" | "inline";
export type LoadingSkeleton = "reader" | "list" | "canvas";

export interface LoadingStateProps {
  variant?: LoadingVariant;
  label: string;
  description?: string;
  skeleton?: LoadingSkeleton;
  meta?: string;
  dots?: boolean;
  className?: string;
  role?: "status" | "alert";
  ariaLabel?: string;
  error?: boolean;
  errorTitle?: string;
  onRetry?: () => void;
  retryLabel?: string;
}

export function LoadingState({
  variant = "inline",
  label,
  description,
  skeleton = "reader",
  meta,
  dots = false,
  className = "",
  role,
  ariaLabel,
  error = false,
  errorTitle = "加载失败",
  onRetry,
  retryLabel = "重新加载",
}: LoadingStateProps): React.ReactElement {
  useInsertionEffect(() => {
    ensureLoadingStyles();
  }, []);

  if (variant === "surface") {
    const resolvedRole = role ?? (error ? "alert" : "status");
    return (
      <div
        className={`mr-load-surface${error ? " mr-load-surface--error" : ""}${className ? ` ${className}` : ""}`}
        role={resolvedRole}
        aria-live={error ? undefined : "polite"}
        aria-label={ariaLabel}
      >
        <div className="mr-load-card">
          {error ? (
            <>
              <span className="mr-load-icon" aria-hidden="true">!</span>
              <div className="mr-load-copy">
                <strong>{errorTitle}</strong>
                {description ? <span>{description}</span> : null}
              </div>
              <p className="mr-load-error-msg">{label}</p>
              {onRetry ? (
                <button type="button" className="mr-load-retry" onClick={onRetry}>
                  {retryLabel}
                </button>
              ) : null}
            </>
          ) : (
            <>
              <span className="mr-spinner mr-spinner--lg" aria-hidden="true" />
              <div className="mr-load-copy">
                <strong>{label}</strong>
                {description ? <span>{description}</span> : null}
              </div>
              <div className="mr-load-card-skel" aria-hidden="true">
                <i className="mr-skel mr-skel--full" />
                <i className="mr-skel mr-skel--mid" />
                <i className="mr-skel mr-skel--short" />
              </div>
            </>
          )}
        </div>
      </div>
    );
  }

  if (variant === "block") {
    return (
      <div
        className={`mr-load-block${className ? ` ${className}` : ""}`}
        role={role ?? "status"}
        aria-live="polite"
        aria-label={ariaLabel}
      >
        <div className="mr-load-block-head">
          <span className="mr-spinner mr-spinner--sm" aria-hidden="true" />
          <span>{label}</span>
        </div>
        {skeleton === "list" ? (
          <div className="mr-load-block-body" aria-hidden="true">
            {[0, 1, 2].map((index) => (
              <div className="mr-load-list-row" key={index}>
                <i className="mr-skel mr-skel--avatar" />
                <div className="mr-load-list-lines">
                  <i className="mr-skel mr-skel--mid" />
                  <i className="mr-skel mr-skel--short" style={{ height: 8 }} />
                </div>
                <i className="mr-skel mr-skel--badge" />
              </div>
            ))}
          </div>
        ) : skeleton === "canvas" ? (
          <div className="mr-load-block-body mr-load-block-body--canvas" aria-hidden="true">
            <i className="mr-skel mr-skel--rect" />
            <i className="mr-skel mr-skel--rect" />
            <i className="mr-skel mr-skel--rect" />
          </div>
        ) : (
          <div className="mr-load-block-body" aria-hidden="true">
            <i className="mr-skel mr-skel--title" />
            <i className="mr-skel mr-skel--full" />
            <i className="mr-skel mr-skel--mid" />
            <i className="mr-skel mr-skel--rect" />
            <i className="mr-skel mr-skel--short" />
          </div>
        )}
      </div>
    );
  }

  if (variant === "pill") {
    return (
      <div
        className={`mr-load-pill${className ? ` ${className}` : ""}`}
        role={role ?? "status"}
        aria-live="polite"
        aria-label={ariaLabel}
      >
        <span className="mr-spinner mr-spinner--sm" aria-hidden="true" />
        <span>{label}</span>
        {meta ? <span className="mr-load-pill-meta">{meta}</span> : null}
        {dots ? <span className="mr-dots" aria-hidden="true"><i /><i /><i /></span> : null}
      </div>
    );
  }

  return (
    <span
      className={`mr-load-inline${className ? ` ${className}` : ""}`}
      role={role ?? "status"}
      aria-live="polite"
      aria-label={ariaLabel}
    >
      <span className="mr-spinner mr-spinner--sm" aria-hidden="true" />
      <span>{label}</span>
    </span>
  );
}
