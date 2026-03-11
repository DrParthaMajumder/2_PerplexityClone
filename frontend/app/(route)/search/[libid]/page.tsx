import SearchInputBox from "../../../_components/search/SearchInputBox";
import ResultTabs, { ResultView } from "../../_components/results/ResultTabs";
import AnswerView from "../../_components/results/AnswerView";
import LinksView from "../../_components/results/LinksView";
import ImagesView from "../../_components/results/ImagesView";
import VideosView from "../../_components/results/VideosView";

export default async function SearchDetail({
  params,
  searchParams,
}: {
  params: Promise<{ libid: string }>;
  searchParams: Promise<{ q?: string; view?: string }>;
}) {
  const { libid } = await params;
  const { q = "", view: rawView } = await searchParams;
  const view: ResultView =
    rawView === "links" || rawView === "images" || rawView === "videos"
      ? rawView
      : "answer";

  return (
    <div className="min-h-screen bg-neutral-50">
      <div className="mx-auto flex min-h-screen max-w-4xl flex-col px-6 pt-6">
        <div className="flex-1 overflow-y-auto pb-44">
          <div className="mt-2">
            <ResultTabs
              activeView={view}
              basePath={`/search/${libid}`}
              query={q}
            />
          </div>
          <div className="mx-auto mt-10 max-w-3xl">
            {view === "answer" && <AnswerView key={`answer:${q}`} />}
            {view === "links" && <LinksView key={`links:${q}`} />}
            {view === "images" && <ImagesView key={`images:${q}`} />}
            {view === "videos" && <VideosView />}

            {view !== "answer" && (
              <div className="hidden">
                <AnswerView key={`answer:bg:${q}`} />
              </div>
            )}
          </div>
        </div>

        <div className="sticky bottom-0 bg-transparent pb-6">
          <div className="mx-auto max-w-3xl rounded-2xl border border-neutral-200/80 bg-white p-3 shadow-lg">
            <SearchInputBox
              initialSearchQuery={""}
              initialSearchType="search"
              initialLibId={libid}
              variant="bottom"
            />
          </div>
        </div>
      </div>
    </div>
  );
}
