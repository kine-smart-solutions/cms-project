from django.http import Http404, HttpResponseRedirect
from django.shortcuts import get_object_or_404
from django.db.models import F

from .models import DownloadableFile


def download_file(request, pk):
    """
    In production (USE_OBJECT_STORAGE=True) file.url is already a signed,
    time-limited URL pointing at object storage -- we redirect the browser
    straight there instead of streaming bytes through Django. This keeps
    file downloads cheap even under load, since the VPS never touches the
    file content itself.
    """
    doc = get_object_or_404(DownloadableFile, pk=pk)
    if not doc.is_public:
        raise Http404

    DownloadableFile.objects.filter(pk=pk).update(download_count=F("download_count") + 1)
    return HttpResponseRedirect(doc.file.url)
