// Main JavaScript file

// Initialize tooltips
document.addEventListener('DOMContentLoaded', function() {
    // Copy buttons on code blocks, including ones added later (tutor replies, saved plans)
    addCopyButtons(document);
    new MutationObserver(() => addCopyButtons(document)).observe(document.body, { childList: true, subtree: true });

    // Escape closes whichever popup the page has
    document.addEventListener('keydown', event => {
        if (event.key !== 'Escape') return;
        if (typeof closeVideo === 'function') closeVideo();
        if (typeof closeModal === 'function') closeModal();
    });

    // AI forms take a few seconds, so block double clicks
    document.querySelectorAll('.busy-form').forEach(form => form.addEventListener('submit', () => {
        const button = form.querySelector('button[type="submit"]');
        button.disabled = true;
        button.textContent = 'The AI is working...';
    }));

    // Auto-expand textareas
    document.querySelectorAll('textarea').forEach(textarea => {
        textarea.addEventListener('input', function() {
            this.style.height = 'auto';
            this.style.height = (this.scrollHeight) + 'px';
        });
    });
});

function addCopyButtons(root) {
    root.querySelectorAll('pre:not([data-copy]) > code').forEach(codeBlock => {
        const pre = codeBlock.parentElement;
        pre.dataset.copy = 'true';
        const button = document.createElement('button');
        button.type = 'button';
        button.className = 'copy-code absolute top-2 right-2 bg-gray-700 text-white px-2 py-1 rounded text-sm';
        button.innerHTML = '<i class="fas fa-copy"></i>';
        button.title = 'Copy code';
        pre.style.position = 'relative';
        pre.appendChild(button);
        button.addEventListener('click', () => {
            navigator.clipboard.writeText(codeBlock.textContent).then(() => {
                button.innerHTML = '<i class="fas fa-check"></i>';
                setTimeout(() => { button.innerHTML = '<i class="fas fa-copy"></i>'; }, 2000);
            });
        });
    });
}
