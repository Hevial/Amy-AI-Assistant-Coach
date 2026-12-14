import type { SourceNode } from "./api"

export interface FileSources {
  fileName: string
  /** The numbers the answer cites this file's sections by, in the given order. */
  ids: number[]
}

/**
 * The cited documents by file: each file once, with the numbers of its sections,
 * in the order the files first appear.
 */
export function groupByFile(documents: SourceNode[]): FileSources[] {
  const files = new Map<string, number[]>()
  for (const source of documents) {
    const name = source.file_name ?? source.title ?? "Document"
    const ids = files.get(name) ?? []
    if (source.id != null) ids.push(source.id)
    files.set(name, ids)
  }
  return [...files].map(([fileName, ids]) => ({ fileName, ids }))
}
