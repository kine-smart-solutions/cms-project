/** @type {import('next').NextConfig} */
const nextConfig = {
  // Every page reads the Host header to pick a tenant, so nothing here can be
  // statically prerendered at build time -- output must stay dynamic.
  output: "standalone",
  // Wagtail serves and links pages with a trailing slash (/about/). Without
  // this, Next 308-redirects every one of those to /about, costing a hop per
  // link and splitting canonical URLs.
  trailingSlash: true,
};

export default nextConfig;
