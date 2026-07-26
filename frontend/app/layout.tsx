import type { ReactNode } from "react";

/**
 * Intentionally bare. Per-site chrome, stylesheets and theme tokens are the
 * tenant Shell's job (components/tenants/<schema>/), because they differ per
 * client -- this layout only exists because Next requires a root one.
 */
export default function RootLayout({ children }: { children: ReactNode }) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  );
}
