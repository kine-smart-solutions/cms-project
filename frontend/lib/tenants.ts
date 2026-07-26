import type { ComponentType, ReactNode } from "react";

import type { Block, SiteInfo } from "./api";

export type ShellProps = { site: SiteInfo; title: string; children: ReactNode };
export type BlockComponent = ComponentType<{ value: any }>;

/**
 * A client site's design. Mirrors what templates/<schema_name>/ used to do:
 * provide a Shell (page chrome) and/or override individual blocks, and
 * anything left out falls back to the shared default.
 */
export type TenantModule = {
  Shell?: ComponentType<ShellProps>;
  blocks?: Record<string, BlockComponent>;
  stylesheet?: string;
};

/**
 * Add one line per client site. Keyed by the tenant's Postgres schema name, so
 * this stays correct when a client changes domain.
 *
 * ponytail: a literal map, not filesystem scanning -- the bundler needs static
 * import paths anyway, and you touch this once per client.
 */
const registry: Record<string, () => Promise<{ default: TenantModule }>> = {
  bwsmb: () => import("@/components/tenants/bwsmb"),
  hotelstar: () => import("@/components/tenants/hotelstar"),
};

export async function loadTenant(schema: string): Promise<TenantModule> {
  const load = registry[schema];
  if (!load) return {};
  return (await load()).default;
}

export function blockKey(block: Block): string {
  return block.type;
}
