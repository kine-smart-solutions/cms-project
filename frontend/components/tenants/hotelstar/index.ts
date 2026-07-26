import type { TenantModule } from "@/lib/tenants";

import Shell from "./Shell";

/**
 * Hotel Star Chitwan's design. Like the pilot, only Shell is customised --
 * every block renders with the shared default component and is styled by
 * public/tenants/hotelstar/site.css.
 *
 * Compare with components/tenants/bwsmb/: identical block library and backend,
 * two sites that look nothing alike.
 */
const hotelstar: TenantModule = {
  Shell,
};

export default hotelstar;
