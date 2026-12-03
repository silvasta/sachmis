"""
Show Elements of the Files Pipeline

- UploadState

"""

from sachmis.data.files.upload import (
    GoogleUploadState,
    UploadState,
    XaiUploadState,
)


def show(x: UploadState):
    pass


tasks = [
    XaiUploadState(x_id="x445"),
    XaiUploadState(x_id="x221"),
    GoogleUploadState(g_uri="u11", g_mime_type="pdf", g_name="name"),
]
