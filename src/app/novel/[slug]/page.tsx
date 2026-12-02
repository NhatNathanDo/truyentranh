import { notFound } from "next/navigation";
import { NovelDetailClient } from "@/components/NovelDetailClient";
import { getAllNovels, getNovelIndex } from "@/lib/novels";

export function generateStaticParams() {
  return getAllNovels().map((n) => ({ slug: n.slug }));
}

export default async function NovelDetailPage({
  params,
}: {
  params: Promise<{ slug: string }>;
}) {
  const { slug } = await params;
  const novel = getAllNovels().find((n) => n.slug === slug);
  const indexData = getNovelIndex(slug);
  if (!novel || !indexData) notFound();

  return <NovelDetailClient novel={novel} indexData={indexData} />;
}
