import time

from fastapi import HTTPException

from app.repositories import weaviate as weaviate_repo
from app.utils.embeddings import generate_embedding
from app.utils.ingestion import (
    clean_text,
    classify_category,
    classify_intent,
    extract_keywords,
    extract_sections,
    generate_hash,
)
from app.utils.logger import log_error, log_info, log_warn
from app.utils.route_handler import handle_route


@handle_route
async def ingest_document(text: str, source: str, trace_id: str) -> dict:
    """
    Orchestrates the full ingestion pipeline:
      1. Extract sections from raw markdown text
      2. Process each section (clean, classify, hash)
      3. Deduplicate against Weaviate
      4. Insert new sections

    Returns a summary of inserted vs skipped counts.
    """
    pipeline_start = time.perf_counter()

    sections = extract_sections(text)
    if not sections:
        log_warn(
            step="ingest_no_sections",
            trace_id=trace_id,
            data={"source": source},
        )
        raise HTTPException(status_code=422, detail="No sections found. Use '## Heading' to divide the document.")

    log_info(
        step="ingest_started",
        trace_id=trace_id,
        data={"source": source, "section_count": len(sections)},
    )

    inserted: list[str] = []
    skipped: list[str] = []
    errors: list[str] = []

    for section in sections:
        title = section["title"]
        section_start = time.perf_counter()

        try:
            # Step 1: clean
            cleaned_content = clean_text(section["content"])
            cleaned_section = {"title": title, "content": cleaned_content}

            # Step 2: classify + enrich
            category    = classify_category(cleaned_section)
            intent_type = classify_intent(cleaned_section)
            keywords    = extract_keywords(title + " " + cleaned_content)
            content_hash = generate_hash(cleaned_content)

            # Step 3: deduplicate
            if await weaviate_repo.hash_exists(content_hash, trace_id):
                skipped.append(title)
                log_info(
                    step="section_skipped_duplicate",
                    trace_id=trace_id,
                    data={"title": title},
                )
                continue

            # Step 4: embed — encode title + content together so the vector
            # captures both the topic (title) and the detail (content).
            vector = await generate_embedding(title + " " + cleaned_content)

            # Step 5: insert
            article = {
                "title":       title,
                "content":     cleaned_content,
                "category":    category,
                "intent_type": intent_type,
                "keywords":    keywords,
                "source":      source,
                "hash":        content_hash,
            }
            await weaviate_repo.insert_article(article, vector, trace_id)
            inserted.append(title)

            log_info(
                step="section_inserted",
                trace_id=trace_id,
                latency_ms=(time.perf_counter() - section_start) * 1000,
                data={
                    "title":       title,
                    "category":    category,
                    "intent_type": intent_type,
                    "keywords":    keywords,
                },
            )

        except HTTPException:
            raise
        except Exception as exc:
            # Log and continue — one bad section should not abort the whole batch
            errors.append(title)
            log_error(
                step="section_ingest_error",
                trace_id=trace_id,
                error=exc,
                data={"title": title},
            )

    total_ms = (time.perf_counter() - pipeline_start) * 1000

    log_info(
        step="ingest_complete",
        trace_id=trace_id,
        latency_ms=total_ms,
        data={
            "total":    len(sections),
            "inserted": len(inserted),
            "skipped":  len(skipped),
            "errors":   len(errors),
        },
    )

    return {
        "total":    len(sections),
        "inserted": len(inserted),
        "skipped":  len(skipped),
        "errors":   errors,  # return titles that failed so caller can act on them
    }
