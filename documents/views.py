from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST
from chat.models import ChatSession
from .forms import DocumentUploadForm
from .models import Document
from .services import delete_document_data, index_document

@login_required
def dashboard_view(request):
    user_docs = Document.objects.filter(user=request.user)
    context = {
        "uploaded_count": user_docs.count(),
        "indexed_count": user_docs.filter(status=Document.Status.INDEXED).count(),
        "session_count": ChatSession.objects.filter(user=request.user).count(),
        "recent_documents": user_docs[:5],
    }
    return render(request, "dashboard.html", context)

@login_required
def document_list_view(request):
    query = request.GET.get("q", "").strip()
    documents = Document.objects.filter(user=request.user)

    if query:
        documents = documents.filter(title__icontains=query)

    return render(
        request,
        "document_list.html",
        {"documents": documents, "query": query},
    )
    
@login_required
def upload_document_view(request):
    if request.method == "POST":
        form = DocumentUploadForm(request.POST, request.FILES)
        if form.is_valid():
            title = form.cleaned_data["title"].strip()

            already_exists = Document.objects.filter(
                user=request.user,
                title__iexact=title,
            ).exists()

            if already_exists:
                messages.error(
                    request,
                    f'"{title}" is already uploaded. Delete the old one first.',
                )
                return redirect("upload_document")

            document = form.save(commit=False)
            document.user = request.user
            document.title = title
            document.status = document.Status.UPLOADED
            document.save()
            index_document(document)

            if document.status == Document.Status.INDEXED:
                messages.success(request, f'"{document.title}" uploaded and indexed successfully.')
            else:
                messages.error(request, f'"{document.title}" uploaded, but indexing failed.')

            return redirect("document_list")
    else:
        form = DocumentUploadForm()

    return render(request, "upload.html", {"form": form})

@login_required
@require_POST
def delete_document_view(request, pk):
    document = get_object_or_404(Document, pk=pk, user=request.user)
    title = document.title

    delete_document_data(document)

    if document.file:
        document.file.delete(save=False)
    document.delete()
    messages.success(request, f'"{title}" deleted.')
    return redirect("document_list")