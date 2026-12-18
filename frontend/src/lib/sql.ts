// Découpage d'une requête SQL pour sa coloration (F27). Le texte reste identique :
// les morceaux mis bout à bout redonnent la requête.
export type TokenKind = 'keyword' | 'string' | 'number' | 'comment' | 'text'

export interface Token {
  kind: TokenKind
  text: string
}

const KEYWORDS = new Set(
  (
    'select from where and or not in is null as on join left right full inner outer cross group by order ' +
    'having limit offset union all distinct with case when then else end asc desc nulls first last between ' +
    'like ilike exists cast over partition filter intersect except true false using interval any'
  ).split(' '),
)
const TOKEN = /(--[^\n]*|\/\*[\s\S]*?\*\/)|('(?:[^']|'')*')|("(?:[^"]|"")*")|(\b\d+(?:\.\d+)?\b)|([\p{L}_][\p{L}\p{N}_]*)/gu

export function tokenize(sql: string): Token[] {
  const tokens: Token[] = []
  const push = (kind: TokenKind, text: string) => {
    if (text) {
      tokens.push({ kind, text })
    }
  }
  let end = 0
  for (const match of sql.matchAll(TOKEN)) {
    const [text, comment, string, , number, word] = match
    push('text', sql.slice(end, match.index))
    if (comment !== undefined) push('comment', text)
    else if (string !== undefined) push('string', text)
    else if (number !== undefined) push('number', text)
    else push(word !== undefined && KEYWORDS.has(word.toLowerCase()) ? 'keyword' : 'text', text)
    end = match.index + text.length
  }
  push('text', sql.slice(end))
  return tokens
}
