import { describe, expect, it } from "vitest"

import type { SourceNode } from "./api"
import { groupByFile } from "./sources"

function doc(id: number, fileName?: string, section?: string): SourceNode {
  return { source_type: "document", id, text: "", file_name: fileName, section }
}

describe("groupByFile", () => {
  it("lists each file once, with the numbers of its sections", () => {
    const documents = [
      doc(1, "rules.md", "Bans"),
      doc(2, "patch.md"),
      doc(3, "rules.md", "Picks"),
    ]
    expect(groupByFile(documents)).toEqual([
      { fileName: "rules.md", ids: [1, 3] },
      { fileName: "patch.md", ids: [2] },
    ])
  })

  it("names a document without a file by its title", () => {
    const titled = { ...doc(1), title: "Rulebook" }
    expect(groupByFile([titled])).toEqual([{ fileName: "Rulebook", ids: [1] }])
  })

  it("returns nothing for no documents", () => {
    expect(groupByFile([])).toEqual([])
  })
})
