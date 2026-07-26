import Notice from "@/components/Notice";
import type { ShellProps } from "@/lib/tenants";

/**
 * Shared default chrome -- the equivalent of templates/base/base.html. A tenant
 * that wants its own look exports a Shell from components/tenants/<schema>/.
 */
export default function Shell({ site, children }: ShellProps) {
  const { theme, notice } = site;

  return (
    <>
      <ThemeTokens site={site} stylesheet="/css/site.css" />
      {notice && <Notice notice={notice} />}

      <header className="site-header">
        {theme.logo && (
          // eslint-disable-next-line @next/next/no-img-element
          <img src={theme.logo} alt="Logo" className="site-logo" />
        )}
      </header>

      <main>{children}</main>

      <footer className="site-footer">
        <p>
          &copy; {new Date().getFullYear()}. All rights reserved.
        </p>
      </footer>
    </>
  );
}

/**
 * Theme tokens as CSS variables, same contract as the old base.html, plus the
 * tenant's stylesheet. React hoists both into <head>.
 */
export function ThemeTokens({ site, stylesheet }: { site: ShellProps["site"]; stylesheet: string }) {
  const { theme } = site;
  const css = `:root{--brand-primary:${theme.primary_color};--brand-secondary:${theme.secondary_color};--brand-font:${theme.font_family};}`;

  return (
    <>
      <link rel="stylesheet" href={stylesheet} precedence="default" />
      {theme.favicon && <link rel="icon" href={theme.favicon} />}
      <style dangerouslySetInnerHTML={{ __html: css }} />
    </>
  );
}
