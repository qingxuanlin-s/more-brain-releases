import React, { useEffect, useRef } from "react";

type HostMarkdownWindow = Window & {
  ragRenderMarkdown?: (element: HTMLElement, source: string) => void;
};

function escapeHtml(raw: string): string {
  return raw
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;")
    .replace(/'/g, "&#39;");
}

function renderInlineMarkdown(line: string): string {
  const codeSpans: string[] = [];
  let text = line.replace(/`([^`]+)`/g, (_match, code: string) => {
    const idx = codeSpans.push(`<code class="psdk-md-inline-code">${escapeHtml(code)}</code>`) - 1;
    return `@@PSDK_CODE_${idx}@@`;
  });

  text = escapeHtml(text);

  // Links [label](url)
  text = text.replace(
    /\[([^\]]+)\]\((https?:\/\/[^\s)]+|\/[^\s)]+|#[^\s)]+)\)/g,
    (_m, label: string, href: string) =>
      `<a href="${href}" target="_blank" rel="noopener noreferrer">${label}</a>`,
  );

  // Bold **text**
  text = text.replace(/\*\*([^*]+)\*\*/g, "<strong>$1</strong>");
  // Italic *text*
  text = text.replace(/(^|[^*])\*([^*\n]+)\*(?!\*)/g, "$1<em>$2</em>");
  // Strikethrough ~~text~~
  text = text.replace(/~~([^~]+)~~/g, "<del>$1</del>");

  return text.replace(/@@PSDK_CODE_(\d+)@@/g, (_m, idxStr: string) => codeSpans[Number(idxStr)] || "");
}

/**
 * 轻量、零外部依赖的内置安全 Markdown -> HTML 转换器（带完整 HTML 转义防 XSS）。
 * 当宿主 `window.ragRenderMarkdown` 尚未就绪或处于独立沙盒环境时作为即时渲染引擎。
 */
export function renderPluginMarkdown(source: string): string {
  const normalized = String(source || "").replace(/\r\n?/g, "\n");
  if (!normalized.trim()) return "";

  const lines = normalized.split("\n");
  const blocks: string[] = [];
  let i = 0;

  while (i < lines.length) {
    const line = lines[i];

    // 1. Fenced code block ```lang ... ```
    const fenceMatch = /^\s*(`{3,}|~{3,})([^\n]*)$/.exec(line);
    if (fenceMatch) {
      const fence = fenceMatch[1];
      const lang = fenceMatch[2].trim();
      const codeLines: string[] = [];
      i++;
      while (i < lines.length && !lines[i].trim().startsWith(fence)) {
        codeLines.push(lines[i]);
        i++;
      }
      if (i < lines.length) i++;
      const langAttr = lang ? ` data-lang="${escapeHtml(lang)}"` : "";
      blocks.push(
        `<pre class="psdk-md-pre"${langAttr}><code>${escapeHtml(codeLines.join("\n"))}</code></pre>`,
      );
      continue;
    }

    // 2. Empty line
    if (!line.trim()) {
      i++;
      continue;
    }

    // 3. Heading #..######
    const headingMatch = /^\s*(#{1,6})\s+(.+?)\s*#*\s*$/.exec(line);
    if (headingMatch) {
      const level = headingMatch[1].length;
      blocks.push(`<h${level} class="psdk-md-h${level}">${renderInlineMarkdown(headingMatch[2])}</h${level}>`);
      i++;
      continue;
    }

    // 4. GFM Table
    if (
      line.includes("|") &&
      i + 1 < lines.length &&
      /^\s*\|?[\s:|-]+\|[\s:|-]*$/.test(lines[i + 1]) &&
      lines[i + 1].includes("-")
    ) {
      const parseCells = (rowText: string) =>
        rowText
          .trim()
          .replace(/^\|/, "")
          .replace(/\|$/, "")
          .split("|")
          .map((c) => renderInlineMarkdown(c.trim()));
      const headers = parseCells(line);
      i += 2;
      const bodyRows: string[][] = [];
      while (i < lines.length && lines[i].trim() && lines[i].includes("|")) {
        bodyRows.push(parseCells(lines[i]));
        i++;
      }
      const thead = `<thead><tr>${headers.map((h) => `<th>${h}</th>`).join("")}</tr></thead>`;
      const tbody = bodyRows.length
        ? `<tbody>${bodyRows.map((r) => `<tr>${r.map((c) => `<td>${c}</td>`).join("")}</tr>`).join("")}</tbody>`
        : "";
      blocks.push(`<div class="psdk-md-table-wrap"><table class="psdk-md-table">${thead}${tbody}</table></div>`);
      continue;
    }

    // 5. Blockquote >
    if (/^\s*>\s?/.test(line)) {
      const quoteLines: string[] = [];
      while (i < lines.length && /^\s*>\s?/.test(lines[i])) {
        quoteLines.push(renderInlineMarkdown(lines[i].replace(/^\s*>\s?/, "")));
        i++;
      }
      blocks.push(`<blockquote class="psdk-md-quote">${quoteLines.join("<br />")}</blockquote>`);
      continue;
    }

    // 6. Unordered or Ordered List
    if (/^\s*(?:[-*+]|\d+\.)\s+/.test(line)) {
      const isOrdered = /^\s*\d+\.\s+/.test(line);
      const tag = isOrdered ? "ol" : "ul";
      const items: string[] = [];
      while (i < lines.length && /^\s*(?:[-*+]|\d+\.)\s+/.test(lines[i])) {
        const itemText = lines[i].replace(/^\s*(?:[-*+]|\d+\.)\s+/, "");
        items.push(`<li>${renderInlineMarkdown(itemText)}</li>`);
        i++;
      }
      blocks.push(`<${tag} class="psdk-md-list">${items.join("")}</${tag}>`);
      continue;
    }

    // 7. Paragraph
    const paraLines: string[] = [];
    while (
      i < lines.length &&
      lines[i].trim() &&
      !/^\s*(?:`{3,}|~{3,}|#{1,6}\s+|>\s?|[-*+]\s+|\d+\.\s+)/.test(lines[i])
    ) {
      paraLines.push(renderInlineMarkdown(lines[i]));
      i++;
    }
    blocks.push(`<p class="psdk-md-p">${paraLines.join("<br />")}</p>`);
  }

  return blocks.join("");
}

export type PluginMarkdownProps = {
  content: string;
  className?: string;
};

/**
 * `@more-brain/plugin-sdk` 通用 Markdown 渲染组件。
 * - 先同步使用 SDK 内置安全转换器渲染 GFM 标题、列表、代码块、表格、加粗与链接；
 * - 若宿主环境的 `window.ragRenderMarkdown`（含 KaTeX 公式、代码复制按钮与本地文件链接增强）已就绪，自动升级为宿主增强渲染。
 */
export function PluginMarkdown({ content, className }: PluginMarkdownProps): React.ReactElement {
  const containerRef = useRef<HTMLDivElement | null>(null);
  const safeHtml = renderPluginMarkdown(content);

  useEffect(() => {
    const el = containerRef.current;
    if (!el) return;
    const hostWin = (typeof window !== "undefined" ? window : undefined) as HostMarkdownWindow | undefined;
    if (typeof hostWin?.ragRenderMarkdown === "function") {
      try {
        hostWin.ragRenderMarkdown(el, content || "");
      } catch {
        // Fallback to built-in rendered HTML if host renderer fails
      }
    }
  }, [content]);

  return (
    <div
      ref={containerRef}
      className={["psdk-markdown-body", className].filter(Boolean).join(" ")}
      data-md={content}
      dangerouslySetInnerHTML={{ __html: safeHtml }}
    />
  );
}
