import { HomeClient } from "@/components/HomeClient";
import { getAllNovels } from "@/lib/novels";

export default function HomePage() {
  const novels = getAllNovels();
  return <HomeClient novels={novels} />;
}
