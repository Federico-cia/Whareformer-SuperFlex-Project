"""Streaming reader of the EPIC "video_annotations" list (large JSON, read in 64 KiB blocks).

Copied verbatim from hpc_campaign.py (15 November campaign, archived on 26 November 2026 in
archivio_codice/20261126_percorsi_superati/) so that full_p01_enrichment.py no longer depends
on the archived campaign code. Behaviour unchanged.
"""
import json
import re


def iter_annotations(stream):
    buffer=''
    while True:
        block=stream.read(65536)
        if not block:raise ValueError('Missing video_annotations')
        buffer+=block
        marker=re.search(r'"video_annotations"\s*:\s*\[',buffer)
        if marker:buffer=buffer[marker.end():];break
        if len(buffer)>4*1024**2:raise ValueError('Unexpected annotation header')
    decoder=json.JSONDecoder()
    while True:
        buffer=buffer.lstrip(' \t\r\n,')
        if buffer.startswith(']'):return
        try:value,end=decoder.raw_decode(buffer)
        except json.JSONDecodeError:
            block=stream.read(65536)
            if not block:raise ValueError('Truncated annotations')
            buffer+=block
            if len(buffer)>16*1024**2:raise ValueError('Oversized annotation record')
            continue
        buffer=buffer[end:];yield value
