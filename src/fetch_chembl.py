#!/usr/bin/env python3
"""Download all BRAF assays and IC50 activities from the official ChEMBL REST API.

Only a complete paginated download is marked COMPLETE. Partial downloads are never
promoted to source evidence, and no synthetic assay results are generated.
"""
from __future__ import annotations
import argparse
import datetime as dt
import hashlib
import json
import os
from pathlib import Path
import time
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

BASE_URL = "https://www.ebi.ac.uk/chembl/api/data"
ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "experiment" / "data" / "raw"
STATUS = ROOT / "experiment" / "data" / "download_status.json"

def timestamp():
    return dt.datetime.now(dt.timezone.utc).isoformat()

def session_factory():
    s = requests.Session()
    retry = Retry(total=5, connect=5, read=5, backoff_factor=1.0,
                  status_forcelist=[429,500,502,503,504], allowed_methods=["GET"])
    s.mount("https://", HTTPAdapter(max_retries=retry))
    s.headers.update({"User-Agent":"DeeplearningFinal-university-research/1.0",
                      "Accept":"application/json"})
    return s

def request_json(session, resource, params=None):
    url = f"{BASE_URL}/{resource}"
    response = session.get(url, params=params or {}, timeout=(15,90))
    response.raise_for_status()
    body = response.json()
    if not isinstance(body, dict):
        raise ValueError(f"Unexpected JSON response from {response.url}")
    return body, response.url

def fetch_collection(session, resource, params, key, path,
                     page_size=500, max_pages=0, delay=.2):
    total=0
    pages=0
    source_total=None
    tmp=path.with_suffix(path.suffix+".tmp")
    h=hashlib.sha256()
    try:
        with tmp.open("wb") as fp:
            while True:
                query={**params,"limit":page_size,"offset":total}
                obj,url=request_json(session,resource+".json",query)
                records=obj.get(key)
                meta=obj.get("page_meta",{})
                if not isinstance(records,list) or not isinstance(meta,dict):
                    raise ValueError(f"Missing {key} or page_meta at {url}")
                if source_total is None:
                    source_total=meta.get("total_count")
                for item in records:
                    line=(json.dumps(item,ensure_ascii=False,sort_keys=True)+"\n").encode("utf-8")
                    fp.write(line)
                    h.update(line)
                total+=len(records)
                pages+=1
                if not meta.get("next"):
                    if source_total is not None and source_total!=total:
                        raise ValueError(f"Page count mismatch {total} vs {source_total}")
                    break
                if max_pages and pages>=max_pages:
                    raise RuntimeError(f"INCOMPLETE --max-pages={max_pages}: {total}/{source_total}")
                if not records:
                    raise ValueError("Empty page despite next cursor")
                time.sleep(delay)
        os.replace(tmp,path)
        return {"status":"COMPLETE","records":total,"total_count":source_total,
                "pages":pages,"sha256":h.hexdigest(),"query":params,
                "data_url":f"{BASE_URL}/{resource}.json"}
    except Exception:
        if tmp.exists():
            tmp.unlink()
        raise

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--target",default="CHEMBL5145")
    p.add_argument("--page-size",type=int,default=500)
    p.add_argument("--max-pages",type=int,default=0,
                   help="For testing only; nonzero truncation causes an explicit failure")
    p.add_argument("--delay",type=float,default=.2)
    args=p.parse_args()
    if not 1<=args.page_size<=1000:
        p.error("--page-size must be 1..1000")
    RAW.mkdir(parents=True,exist_ok=True)
    metadata={"requested_target":args.target,"started_utc":timestamp(),
              "status":"RUNNING","api_base":BASE_URL,"queries":{},"issues":[]}
    s=session_factory()
    try:
        target,target_url=request_json(s,f"target/{args.target}.json")
        if target.get("target_chembl_id")!=args.target:
            raise ValueError("Target ID mismatch in official API record")
        tmp=RAW/"target.json.tmp"
        tmp.write_text(json.dumps(target,ensure_ascii=False,indent=2),encoding="utf-8")
        os.replace(tmp,RAW/"target.json")
        metadata["target_url"]=target_url
        for resource,params,key,name in [
            ("assay",{"target_chembl_id":args.target},"assays","assays.jsonl"),
            ("activity",{"target_chembl_id":args.target,"standard_type":"IC50"},
             "activities","ic50_activities.jsonl")]:
            print(f"Downloading {resource} ...",flush=True)
            details=fetch_collection(s,resource,params,key,RAW/name,
                                     args.page_size,args.max_pages,args.delay)
            metadata["queries"][resource]=details
            print(f"  records={details['records']} pages={details['pages']}",flush=True)
        metadata["status"]="COMPLETE"
    except Exception as exc:
        metadata["status"]="FAILED"
        metadata["issues"].append({"type":type(exc).__name__,
                                  "message":str(exc),"time_utc":timestamp()})
        print("FAILED: "+str(exc),flush=True)
    finally:
        metadata["finished_utc"]=timestamp()
        STATUS.parent.mkdir(parents=True,exist_ok=True)
        STATUS.write_text(json.dumps(metadata,ensure_ascii=False,indent=2),encoding="utf-8")
    if metadata["status"]!="COMPLETE":
        raise SystemExit(1)

if __name__=="__main__":
    main()
