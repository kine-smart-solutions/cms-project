import Notice from "@/components/Notice";
import { ThemeTokens } from "@/components/Shell";
import type { ShellProps } from "@/lib/tenants";

const SITE_NAME = "Hotel Star Chitwan";
const PHONE = "+977-056-560992";
const EVENTS_PHONE = "+977 9855051992";
const EMAIL = "info@hotelstarchitwan.com";

/**
 * Hotel Star Chitwan's chrome, replicating hotelstarchitwan.com: white sticky
 * header with the logo left and an uppercase menu right, dark footer.
 *
 * Nav mirrors the live Joomla menu. Those pages don't exist in Wagtail yet, so
 * the links 404 until an editor creates each one; the paths match the
 * originals so they light up as pages are added.
 */
const NAV = [
  { label: "Home", href: "/" },
  { label: "Services", href: "/services/" },
  { label: "Facilities", href: "/facilities/" },
  { label: "Menu & Tarrif", href: "/menu-tarrif/" },
  { label: "Contact", href: "/contact/" },
];

export default function HotelStarShell({ site, children }: ShellProps) {
  const { theme, notice } = site;

  return (
    <div className="hs-body">
      <ThemeTokens site={site} stylesheet="/tenants/hotelstar/site.css" />
      {notice && <Notice notice={notice} />}

      <header className="hs-header">
        <div className="hs-header__inner">
          <a href="/">
            {theme.logo ? (
              // eslint-disable-next-line @next/next/no-img-element
              <img src={theme.logo} alt={SITE_NAME} className="hs-logo" />
            ) : (
              <span className="hs-logo-text">{SITE_NAME}</span>
            )}
          </a>

          <nav className="hs-nav" aria-label="Main">
            {NAV.map((item) => (
              <a key={item.href} href={item.href}>
                {item.label}
              </a>
            ))}
          </nav>

          <a className="hs-header__phone" href={`tel:${PHONE.replace(/[^+\d]/g, "")}`}>
            {PHONE}
          </a>
        </div>
      </header>

      <main className="hs-main">{children}</main>

      <footer className="hs-footer">
        <div className="hs-footer__inner">
          <div>
            <h4>{SITE_NAME}</h4>
            <p>Ratnanagar, Chitwan, Nepal</p>
          </div>
          <div>
            <h4>Reservations</h4>
            <p>
              <a href={`tel:${PHONE.replace(/[^+\d]/g, "")}`}>{PHONE}</a>
            </p>
            <p>
              <a href={`mailto:${EMAIL}`}>{EMAIL}</a>
            </p>
          </div>
          <div>
            <h4>Events &amp; Catering</h4>
            <p>For wedding parties and any kinds of events.</p>
            <p>
              <a href={`tel:${EVENTS_PHONE.replace(/[^+\d]/g, "")}`}>{EVENTS_PHONE}</a>
            </p>
          </div>
        </div>
        <div className="hs-footer__bar">
          <p>
            &copy; {new Date().getFullYear()} {SITE_NAME}. All rights reserved.
          </p>
        </div>
      </footer>
    </div>
  );
}
