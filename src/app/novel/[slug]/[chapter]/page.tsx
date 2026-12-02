import { notFound } from "next/navigation";
import { ReaderClient } from "@/components/ReaderClient";
import { getAllNovels, getChapterContent, getNovelIndex } from "@/lib/novels";

export function generateStaticParams() {
  const params: { slug: string; chapter: string }[] = [];
  for (const novel of getAllNovels()) {
    const idx = getNovelIndex(novel.slug);
    if (!idx) continue;
    for (const ch of idx.chapters) {
      params.push({ slug: novel.slug, chapter: String(ch.index) });
    }
  }
  return params;
}

export default async function ReaderPage({
  params,
}: {
  params: Promise<{ slug: string; chapter: string }>;
}) {
  const { slug, chapter } = await params;
  const chapterIndex = Number(chapter);
  if (!Number.isInteger(chapterIndex) || chapterIndex < 0) notFound();

  const indexData = getNovelIndex(slug);
  const content = getChapterContent(slug, chapterIndex);
  if (!indexData || !content) notFound();

  return <ReaderClient slug={slug} indexData={indexData} chapter={content} />;
}
