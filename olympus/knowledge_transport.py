"""Read-only Hermes transport for the existing Capability Platform. No copied tokens."""
from pathlib import Path
import json
import os
from urllib.parse import urlsplit

ROOT=Path('/rescue')
URL=os.environ.get("OLYMPUS_KNOWLEDGE_MCP_URL")
KEY='SHARED_CAPABILITIES_MCP_TOKEN'
READ=frozenset('search_capabilities get_capability get_skill_content search_knowledge read_knowledge_document get_knowledge_metadata search_wiki get_wiki_entry'.split())

class Reader:
    def __init__(self,url=URL):
        if url is None:
            raise ValueError("Configure OLYMPUS_KNOWLEDGE_MCP_URL on the host")
        endpoint = urlsplit(url)
        if endpoint.scheme != "https" or not endpoint.hostname or endpoint.username is not None:
            raise ValueError("Invalid knowledge endpoint")
        if endpoint.hostname == "agentwikis.com":
            if url == URL:
                raise ValueError("A public endpoint cannot be the authenticated platform")
            headers = {}
        elif url == URL:
            from dotenv import dotenv_values
            token=dotenv_values(ROOT/'.env',interpolate=False)[KEY]
            if not token:raise ValueError('No knowledge authentication')
            headers={'Authorization':'Bearer '+token}
        else:raise ValueError('Unsupported knowledge source')
        import httpx
        self.url=url
        self.client=httpx.Client(timeout=2.5,follow_redirects=False,trust_env=False,
            headers={**headers,'Accept':'application/json, text/event-stream'})
        self.counter=0
    def close(self):self.client.close()
    def __enter__(self):
        try:
            self.rpc('initialize',dict(protocolVersion='2025-03-26',capabilities={},clientInfo=dict(name='hermes-knowledge',version='1')))
            self.rpc('notifications/initialized',{},False)
            return self
        except Exception:
            self.close();raise
    def __exit__(self,*args):self.close()
    def rpc(self,method,params,reply=True):
        self.counter+=1
        msg=dict(jsonrpc='2.0',method=method,params=params)
        if reply:msg['id']=self.counter
        with self.client.stream('POST',self.url,json=msg) as r:
            r.raise_for_status()
            if 'mcp-session-id' in r.headers:self.client.headers['Mcp-Session-Id']=r.headers['mcp-session-id']
            if not reply:return
            buf=bytearray()
            for part in r.iter_bytes():
                buf.extend(part)
                if len(buf)>2**21:raise ValueError('Oversized response')
                if b'data:' in buf and (b'\n\n' in buf or b'\r\n\r\n' in buf):
                    for line in buf.splitlines():
                        if line.startswith(b'data:'):
                            try:v=json.loads(line[5:])
                            except ValueError:continue
                            if v.get('id')==self.counter:return v['result']
            v=json.loads(buf)
            if v.get('id')!=self.counter:raise ValueError('Response id mismatch')
            return v['result']
    def call(self,name,**arguments):
        if name not in READ or self.url!=URL:raise ValueError('Not a platform read')
        v=self.rpc('tools/call',dict(name=name,arguments=arguments))
        if v.get('isError'):raise ValueError('Resource unavailable')
        return v.get('structuredContent') or json.loads(v['content'][0]['text'])
