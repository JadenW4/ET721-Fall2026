const form = document.getElementById('uploadForm');
const message = document.getElementById('message');
const gallery = document.getElementById('gallery');
const uploadButton = form.querySelector('button');

async function api(url, options) {
    const response = await fetch(url, options);
    const data = await response.json();
    if (!response.ok) throw new Error(data.message || 'Request failed.');
    return data;
}

async function loadGallery() {
    const images = await api('/images');
    gallery.replaceChildren();
    if (!images.length) {
        gallery.textContent = 'No images uploaded yet.';
        return;
    }
    for (const item of images) {
        const card = document.createElement('div');
        card.className = 'card';
        const image = document.createElement('img');
        image.src = item.url;
        image.alt = item.name;
        const name = document.createElement('p');
        name.textContent = item.name;
        const button = document.createElement('button');
        button.className = 'btndelete';
        button.textContent = 'Delete';
        button.addEventListener('click', async () => {
            if (!confirm('Delete this image?')) return;
            button.disabled = true;
            try {
                const result = await api(`/delete/${item.id}`, {method: 'DELETE'});
                message.textContent = result.message;
                await loadGallery();
            } catch (error) {
                message.textContent = error.message;
            } finally {
                button.disabled = false;
            }
        });
        card.append(image, name, button);
        gallery.append(card);
    }
}

form.addEventListener('submit', async event => {
    event.preventDefault();
    uploadButton.disabled = true;
    message.textContent = 'Uploading...';
    try {
        const result = await api('/upload', {method: 'POST', body: new FormData(form)});
        message.textContent = result.message;
        form.reset();
        await loadGallery();
    } catch (error) {
        message.textContent = error.message;
    } finally {
        uploadButton.disabled = false;
    }
});

loadGallery().catch(error => { message.textContent = error.message; });
