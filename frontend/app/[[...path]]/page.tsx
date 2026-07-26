import { notFound } from "next/navigation";
import type { Metadata } from "next";

import DefaultShell from "@/components/Shell";
import { defaultBlocks } from "@/components/blocks";
import { getPageByPath, getSiteInfo } from "@/lib/api";
import { loadTenant } from "@/lib/tenants";

type Props = { params: Promise<{ path?: string[] }> };

function pathFrom(segments?: string[]): string {
  return "/" + (segments?.length ? segments.join("/") + "/" : "");
}

export async function generateMetadata({ params }: Props): Promise<Metadata> {
  const page = await getPageByPath(pathFrom((await params).path));
  if (!page) return {};
  return {
    title: page.meta.seo_title || page.title,
    description: page.meta.search_description || undefined,
  };
}

export default async function CmsPage({ params }: Props) {
  const path = pathFrom((await params).path);

  // Both are tenant-scoped: getSiteInfo tells us which client this is, and the
  // page comes from that client's own schema.
  const [site, page] = await Promise.all([getSiteInfo(), getPageByPath(path)]);
  if (!page) notFound();

  // Same fallback rule the Django templates used: the tenant's component wins,
  // otherwise the shared default renders.
  const tenant = await loadTenant(site.schema);
  const Shell = tenant.Shell ?? DefaultShell;
  const blocks = { ...defaultBlocks, ...(tenant.blocks ?? {}) };

  return (
    <Shell site={site} title={page.title}>
      {page.body?.map((block) => {
        const Block = blocks[block.type];
        // An unknown block means the frontend is behind the block library --
        // skip it rather than crash the whole page.
        if (!Block) return null;
        return <Block key={block.id} value={block.value} />;
      })}
    </Shell>
  );
}
