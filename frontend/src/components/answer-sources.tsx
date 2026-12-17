import { FileText, Globe, LibraryBig } from "lucide-react"

import {
  Trace,
  TraceCollapsible,
  TraceCollapsibleContent,
  TraceCollapsibleTrigger,
  TraceIcon,
  TraceLine,
  TraceTitle,
} from "@/components/ui/trace"
import type { SourceNode } from "@/lib/api"
import { groupByFile } from "@/lib/sources"

/**
 * The sources of a finished answer, folded under "Sources (n)": the files it
 * cites, each once with the numbers of its sections, then the web pages it used.
 */
export function AnswerSources({
  documents,
  webSources,
}: {
  documents: SourceNode[]
  webSources: SourceNode[]
}) {
  const files = groupByFile(documents)
  const count = files.length + webSources.length
  if (count === 0) return null

  return (
    <Trace>
      <TraceCollapsible>
        <TraceCollapsibleTrigger>
          <TraceLine>
            <TraceIcon>
              <LibraryBig />
            </TraceIcon>
            <TraceTitle>Sources ({count})</TraceTitle>
          </TraceLine>
        </TraceCollapsibleTrigger>
        <TraceCollapsibleContent>
          <ul className="flex flex-col gap-1.5">
            {files.map(({ fileName, ids }) => (
              <li key={`doc-${fileName}`}>
                <TraceLine>
                  <TraceIcon>
                    <FileText />
                  </TraceIcon>
                  <TraceTitle>
                    {ids.map((id) => `[${id}]`).join(" ")} {fileName}
                  </TraceTitle>
                </TraceLine>
              </li>
            ))}
            {webSources.map((source) => (
              <li key={`web-${source.url}`}>
                <a href={source.url} target="_blank" rel="noreferrer">
                  <TraceLine>
                    <TraceIcon>
                      <Globe />
                    </TraceIcon>
                    <TraceTitle>{source.title || source.url}</TraceTitle>
                  </TraceLine>
                </a>
              </li>
            ))}
          </ul>
        </TraceCollapsibleContent>
      </TraceCollapsible>
    </Trace>
  )
}
