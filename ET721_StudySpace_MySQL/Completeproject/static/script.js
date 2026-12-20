document.querySelectorAll('form[data-confirm]').forEach(form => form.addEventListener('submit', event => { if (!window.confirm('Delete this item permanently?')) event.preventDefault(); }));
