import type { MetadataRoute } from "next";

export const dynamic = "force-static";

export default function sitemap(): MetadataRoute.Sitemap {
  const lastModified = new Date("2026-12-17T00:00:00.000Z");
  return [
    { url: "https://www.traceopsai.tech/", lastModified, changeFrequency: "weekly", priority: 1.0 },
    { url: "https://www.traceopsai.tech/console/", lastModified, changeFrequency: "weekly", priority: 0.9 },
    { url: "https://www.traceopsai.tech/privacy/", lastModified, changeFrequency: "monthly", priority: 0.5 },
    { url: "https://www.traceopsai.tech/terms/", lastModified, changeFrequency: "monthly", priority: 0.5 },
  ];
}
