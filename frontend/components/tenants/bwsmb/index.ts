import type { TenantModule } from "@/lib/tenants";

import Shell from "./Shell";

/**
 * BWSMB's design. Only Shell is customised: every block renders with the shared
 * default component and is styled by public/tenants/bwsmb/site.css. That is the
 * whole "same backend, different design" claim in one file.
 *
 * To give BWSMB its own hero markup rather than just its own styling, add:
 *   import Hero from "./blocks/Hero";
 *   blocks: { hero: Hero },
 */
const bwsmb: TenantModule = {
  Shell,
};

export default bwsmb;
