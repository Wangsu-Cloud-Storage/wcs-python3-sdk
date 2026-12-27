#!/usr/bin/python
## -*- coding: utf-8 -*-
import requests
from io import BytesIO
from requests_toolbelt import MultipartEncoder

from wcs.services.simpleupload import SimpleUpload

class StreamUpload(SimpleUpload):
    """流地址上传类
    该类继承自普通上传类，用于流地址上传，与普通上传相比差别是源数据来源于一个公网URL由URL获取到数据内容之后，不是落盘而是写入内存，再调用普通上传API完成上传
    """   
    def __init__(self, url):
        super(StreamUpload, self).__init__(url)

    def _gernerate_content(self, stream):
        memory = BytesIO()
        try:
            file = requests.get(stream)
        except (requests.exceptions.MissingSchema, requests.exceptions.InvalidSchema) as exc:
            # 有效的源地址也可能重定向到不支持的协议，保留这类错误。
            if isinstance(stream, str) and stream.lstrip().lower().startswith(('http://', 'https://')):
                raise
            raise type(exc)(
                "stream_upload requires an HTTP or HTTPS URL. "
                "For a local file, use simple_upload(path, bucket, key).",
                request=exc.request, response=exc.response
            ) from None
        memory.write(file.content)
        return memory

    def upload(self, stream,token,key):
        memory = self._gernerate_content(stream)
        url,encoder,headers = super(StreamUpload, self)._gernerate_tool(memory,token,key)
        return super(StreamUpload,self)._upload(url,encoder,headers,memory)
