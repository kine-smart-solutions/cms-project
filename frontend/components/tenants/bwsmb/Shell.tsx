import Notice from "@/components/Notice";
import { ThemeTokens } from "@/components/Shell";
import type { ShellProps } from "@/lib/tenants";

const SITE_NAME = "Bharatpur Water Supply Management Board";

/**
 * BWSMB's chrome, replicating bwsmb.org.np: the wide logo banner on white over
 * a dark teal nav bar.
 *
 * The nav mirrors the live Joomla site's menu. Those pages don't exist in
 * Wagtail yet, so the links 404 until an editor creates each one — the paths
 * match the originals so they light up as pages are added.
 */
const NAV = [
  { label: "Home", href: "/" },
  { label: "Organizations", href: "/organizations/" },
  { label: "Miscellaneous", href: "/miscellaneous/" },
  { label: "Publications", href: "/publications/" },
  { label: "Notices", href: "/notices/" },
  { label: "Gallery", href: "/gallery/" },
  { label: "Contact", href: "/contact/" },
];

export default function BwsmbShell({ site, children }: ShellProps) {
  const { theme, notice } = site;

  return (
    <div className="bwsmb-body">
      <ThemeTokens site={site} stylesheet="/tenants/bwsmb/site.css" />
      {notice && <Notice notice={notice} />}

      <div className="bwsmb-topbar">
        <a href="/">
          {theme.logo ? (
            // eslint-disable-next-line @next/next/no-img-element
            <img src={theme.logo} alt={SITE_NAME} className="bwsmb-logo" />
          ) : (
            <span className="bwsmb-logo-text">{SITE_NAME}</span>
          )}
        </a>
      </div>

      <nav className="bwsmb-nav" aria-label="Main">
        <div className="bwsmb-nav__inner">
          {NAV.map((item) => (
            <a key={item.href} href={item.href}>
              {item.label}
            </a>
          ))}
        </div>
      </nav>

      <main className="bwsmb-main">{children}</main>

      <footer className="bwsmb-footer">
        <p>
          &copy; {new Date().getFullYear()} BWSMB. Designed By{" "}
          <a href="https://avconsults.com" rel="noopener noreferrer">
            AVASS
          </a>
        </p>
      </footer>
    </div>
  );
}
