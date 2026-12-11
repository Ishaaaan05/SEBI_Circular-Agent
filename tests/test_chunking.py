from app.index.chunking import chunk_pages


def test_long_page_is_split_with_overlap():
    text = "abcdefghij" * 250  # 2500 characters
    chunks = chunk_pages([(1, text)], size=1000, overlap=150)
    assert len(chunks) == 3
    assert all(c["page"] == 1 for c in chunks)
    # the last 150 chars of a chunk are the first 150 chars of the next one
    assert chunks[0]["text"][-150:] == chunks[1]["text"][:150]
    # nothing is lost: the whole page is covered
    assert chunks[0]["text"].startswith(text[:50])
    assert chunks[-1]["text"].endswith(text[-50:])


def test_tiny_text_is_dropped():
    assert chunk_pages([(1, "too short")]) == []


def test_chunks_do_not_cross_page_boundaries():
    pages = [(1, "x" * 1200), (2, "y" * 1200)]
    chunks = chunk_pages(pages)
    assert {c["page"] for c in chunks} == {1, 2}
    for c in chunks:
        assert set(c["text"]) == ({"x"} if c["page"] == 1 else {"y"})


def test_empty_input():
    assert chunk_pages([]) == []