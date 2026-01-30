from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db import IntegrityError
from django import forms
from django.http import HttpResponse
import qrcode
from io import BytesIO
from .models import ShortURL
from .forms import URLForm
from .utils import generate_short_key


@login_required
def dashboard(request):
    urls = ShortURL.objects.filter(user=request.user)
    return render(request, 'shortener/dashboard.html', {'urls': urls})


@login_required
def create_url(request):
    if request.method == 'POST':
        form = URLForm(request.POST)
        if form.is_valid():
            url = form.save(commit=False)
            url.user = request.user
            
            if url.custom_alias:
                url.short_key = url.custom_alias
                try:
                    url.save()
                except IntegrityError:
                    messages.error(request, 'This custom alias is already taken.')
                    return render(request, 'shortener/create_url.html', {'form': form})
            else:
                max_attempts = 10
                for attempt in range(max_attempts):
                    short_key = generate_short_key(url.original_url, request.user.id + attempt)
                    url.short_key = short_key
                    try:
                        url.save()
                        break
                    except IntegrityError:
                        if attempt == max_attempts - 1:
                            messages.error(request, 'Failed to generate unique short key. Please try again.')
                            return render(request, 'shortener/create_url.html', {'form': form})
                        continue
            
            messages.success(request, f'Short URL created successfully: {url.short_key}')
            return redirect('shortener:dashboard')
    else:
        form = URLForm()
    
    return render(request, 'shortener/create_url.html', {'form': form})


@login_required
def edit_url(request, pk):
    url = get_object_or_404(ShortURL, pk=pk, user=request.user)
    
    if request.method == 'POST':
        form = URLForm(request.POST, instance=url)
        if form.is_valid():
            url_obj = form.save(commit=False)
            url_obj.custom_alias = None
            url_obj.save()
            messages.success(request, 'URL updated successfully.')
            return redirect('shortener:dashboard')
    else:
        form = URLForm(instance=url)
        form.fields['custom_alias'].widget = forms.HiddenInput()
    
    return render(request, 'shortener/edit_url.html', {'form': form, 'url': url})


@login_required
def delete_url(request, pk):
    url = get_object_or_404(ShortURL, pk=pk, user=request.user)
    
    if request.method == 'POST':
        url.delete()
        messages.success(request, 'URL deleted successfully.')
        return redirect('shortener:dashboard')
    
    return render(request, 'shortener/delete_url.html', {'url': url})


def redirect_url(request, short_key):
    url = get_object_or_404(ShortURL, short_key=short_key)
    
    if url.is_expired():
        response = render(request, 'shortener/expired.html', {'url': url})
        response['Cache-Control'] = 'no-cache, no-store, must-revalidate'
        response['Pragma'] = 'no-cache'
        response['Expires'] = '0'
        return response
    
    url.increment_clicks()
    response = redirect(url.original_url)
    response['Cache-Control'] = 'no-cache, no-store, must-revalidate'
    response['Pragma'] = 'no-cache'
    response['Expires'] = '0'
    return response


@login_required
def generate_qr_code(request, pk):
    url = get_object_or_404(ShortURL, pk=pk, user=request.user)
    short_url = request.build_absolute_uri(f'/{url.short_key}/')
    
    qr = qrcode.QRCode(version=1, box_size=10, border=4)
    qr.add_data(short_url)
    qr.make(fit=True)
    
    img = qr.make_image(fill_color="black", back_color="white")
    buffer = BytesIO()
    img.save(buffer, format='PNG')
    buffer.seek(0)
    
    return HttpResponse(buffer.getvalue(), content_type='image/png')
