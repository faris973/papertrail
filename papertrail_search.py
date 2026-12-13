"""Read-only search for Papertrail indexes. Requires Python with SQLite FTS5."""
import argparse
from contextlib import closing
import json
from pathlib import Path
import re
import sqlite3


def matching_pages(conn, words):
    match = ' AND '.join('"' + word + '"*' for word in words)
    return [dict(r) for r in conn.execute("SELECT files.id,files.path,files.stamp AS version,files.error,pages.page,pages.name,snippet(pages,3,char(1),char(2),' … ',42) AS snippet FROM pages JOIN files ON files.id=pages.file_id WHERE pages MATCH ? ORDER BY bm25(pages,0,0,3,1)", (match,))]


def query_words(query):
    words = re.findall(r'\w+', query, re.UNICODE)[:20]
    filler = {'where', 'is', 'are', 'my', 'the', 'a', 'an', 'find', 'show', 'me', 'please', 'for', 'of'}
    meaningful = [word for word in words if word.lower() not in filler]
    return meaningful or words


def group_results(rows, conn):
    counts = dict(conn.execute('SELECT file_id,count(*) FROM pages GROUP BY file_id'))
    grouped = {}
    for row in rows:
        file_id = row['id']
        if file_id in grouped:
            grouped[file_id]['matching_pages'].append(row['page'])
            continue
        row['matching_pages'] = [row['page']]
        row['page_count'] = counts.get(file_id, 1)
        row['kind'] = 'image' if row.get('is_image') else 'pdf' if Path(row['path']).suffix.lower() == '.pdf' else 'text'
        row['available'] = Path(row['path']).is_file()
        row['modified_ns'] = int(row['version'].split(':')[0])
        grouped[file_id] = row
    return list(grouped.values())


def search(index, query):
    """Return ranked files for a text query without initializing the desktop app."""
    words = query_words(query)
    if not words:
        return []
    uri = Path(index).resolve().as_uri() + '?mode=ro'
    with closing(sqlite3.connect(uri, uri=True)) as conn:
        conn.row_factory = sqlite3.Row
        conn.execute('BEGIN')
        rows = matching_pages(conn, words)
        photos = {r[0] for r in conn.execute('SELECT file_id FROM photos')}
        for row in rows:
            row['is_image'] = row['id'] in photos
            row['match_type'] = 'text'
            row['snippet'] = row['snippet'].replace(chr(1), '').replace(chr(2), '')
        return group_results(rows, conn)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('index', type=Path)
    parser.add_argument('query')
    args = parser.parse_args()
    try:
        print(json.dumps(search(args.index, args.query), indent=2))
    except sqlite3.Error as error:
        parser.error(str(error))
