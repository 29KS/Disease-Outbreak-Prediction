"""PubMed metadata/abstract retrieval plus permitted PMC full-text retrieval via BioC."""
import os
import xml.etree.ElementTree as ET
import httpx

EUTILS = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils"
BIOC = "https://www.ncbi.nlm.nih.gov/research/bionlp/RESTful/pmcoa.cgi/BioC_json"

async def search_pubmed(symptoms: list[str], diseases: list[str] | None = None, limit: int = 8) -> dict:
    terms = [str(x).strip() for x in (diseases or [])[:5] if str(x).strip()]
    terms.extend(str(x).strip() for x in symptoms[:4] if str(x).strip())
    if not terms:
        return {"available": False, "records": [], "message": "No terms available for research retrieval."}
    query = " OR ".join(f'"{term.replace(chr(34), "")}"[Title/Abstract]' for term in terms[:8])
    common = {"email": os.getenv("NCBI_EMAIL", ""), "tool": "DiseaseSenseAcademicPrototype"}
    if os.getenv("NCBI_API_KEY"): common["api_key"] = os.getenv("NCBI_API_KEY")
    headers = {"User-Agent": "DiseaseSenseAcademicProject/1.0"}
    try:
        async with httpx.AsyncClient(timeout=30.0, headers=headers) as client:
            search = await client.get(f"{EUTILS}/esearch.fcgi", params={**common, "db":"pubmed", "term":query, "retmax":limit, "retmode":"json", "sort":"relevance"})
            search.raise_for_status()
            ids = search.json().get("esearchresult", {}).get("idlist", [])
            if not ids:
                return {"available": True, "records": [], "query": query, "message": "No matching PubMed records found."}
            fetch = await client.get(f"{EUTILS}/efetch.fcgi", params={**common, "db":"pubmed", "id":",".join(ids), "retmode":"xml"})
            fetch.raise_for_status()
            root = ET.fromstring(fetch.text)
            records = []
            for article in root.findall(".//PubmedArticle"):
                pmid = article.findtext(".//PMID") or ""
                title_node = article.find(".//ArticleTitle")
                title = " ".join("".join(title_node.itertext()).split()) if title_node is not None else "Title unavailable"
                parts = []
                for node in article.findall(".//Abstract/AbstractText"):
                    label = node.attrib.get("Label")
                    val = " ".join("".join(node.itertext()).split())
                    if val: parts.append((f"{label}: " if label else "") + val)
                abstract = " ".join(parts)
                pmcid = next(("".join(x.itertext()) for x in article.findall(".//PubmedData/ArticleIdList/ArticleId") if x.attrib.get("IdType") == "pmc"), "")
                rec = {"pmid":pmid,"title":title,"pubdate":article.findtext(".//PubDate/Year") or article.findtext(".//PubDate/MedlineDate"),
                       "source":article.findtext(".//Journal/Title"),"abstract":abstract,"pmcid":pmcid or None,
                       "pubmed_url":f"https://pubmed.ncbi.nlm.nih.gov/{pmid}/" if pmid else None,
                       "full_text_url":f"https://pmc.ncbi.nlm.nih.gov/articles/{pmcid}/" if pmcid else None,
                       "content_type":"abstract" if abstract else "citation_only","full_text_excerpt":None}
                records.append(rec)
            # PMC BioC contains full text only for articles available through PMC's supported service.
            async def fetch_bioc(rec):
                if not rec.get("pmcid"): return
                try:
                    r = await client.get(f"{BIOC}/{rec['pmcid']}/unicode")
                    if r.status_code == 200:
                        payload = r.json()
                        chunks = []
                        for doc in payload if isinstance(payload, list) else []:
                            for passage in doc.get("passages", []):
                                text = (passage.get("text") or "").strip()
                                section = passage.get("infons", {}).get("section_type") or passage.get("infons", {}).get("section") or ""
                                if text and section.lower() not in {"ref", "references", "ack_funding"}:
                                    chunks.append((f"[{section}] " if section else "") + text)
                        if chunks:
                            rec["full_text_excerpt"] = "\n".join(chunks)[:12000]
                            rec["content_type"] = "pmc_full_text_excerpt"
                except Exception:
                    return
            await __import__("asyncio").gather(*(fetch_bioc(r) for r in records))
            return {"available": True,"query":query,"records":records,
                    "message":"Retrieved PubMed abstracts and, where available through PMC BioC, limited full-text excerpts. Reuse rights depend on each article's licence; linked full text is not automatically reusable."}
    except Exception as exc:
        return {"available":False,"records":[],"message":f"PubMed retrieval unavailable ({type(exc).__name__})."}
