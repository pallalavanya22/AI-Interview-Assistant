/**
 * AI Interview Assistant - Frontend Interactions & Utilities
 */

document.addEventListener('DOMContentLoaded', () => {
    // 1. Highlight active navigation link based on current pathname
    const currentPath = window.location.pathname;
    const navLinks = document.querySelectorAll('.nav-link-custom');

    navLinks.forEach(link => {
        const href = link.getAttribute('href');
        if (href && (currentPath === href || (href !== '/' && currentPath.startsWith(href)))) {
            link.classList.add('active');
        }
    });

    // 2. Setup Drag & Drop File Uploads
    const dropzones = document.querySelectorAll('.upload-dropzone');
    dropzones.forEach(zone => {
        const fileInput = zone.querySelector('input[type="file"]');
        const filenameDisplay = zone.querySelector('.file-chosen-name');

        if (!fileInput) return;

        ['dragenter', 'dragover'].forEach(eventName => {
            zone.addEventListener(eventName, (e) => {
                e.preventDefault();
                e.stopPropagation();
                zone.classList.add('dragover');
            }, false);
        });

        ['dragleave', 'drop'].forEach(eventName => {
            zone.addEventListener(eventName, (e) => {
                e.preventDefault();
                e.stopPropagation();
                zone.classList.remove('dragover');
            }, false);
        });

        zone.addEventListener('drop', (e) => {
            const dt = e.dataTransfer;
            const files = dt.files;
            if (files.length > 0) {
                fileInput.files = files;
                updateFileNameDisplay(files[0]);
            }
        });

        fileInput.addEventListener('change', () => {
            if (fileInput.files.length > 0) {
                updateFileNameDisplay(fileInput.files[0]);
            }
        });

        function updateFileNameDisplay(file) {
            if (filenameDisplay) {
                filenameDisplay.innerHTML = `
                    <div class="alert alert-success py-2 px-3 mt-3 mb-0 d-inline-flex align-items-center gap-2">
                        <i class="bi bi-file-earmark-check-fill fs-5"></i>
                        <span>Selected: <strong>${escapeHtml(file.name)}</strong> (${(file.size / 1024).toFixed(1)} KB)</span>
                    </div>
                `;
            }
        }
    });

    // 3. Form Submission Spinners (Prevent double-submit & show loading state)
    const formsWithSubmit = document.querySelectorAll('form[data-loading-text]');
    formsWithSubmit.forEach(form => {
        form.addEventListener('submit', () => {
            const submitBtn = form.querySelector('button[type="submit"]');
            if (submitBtn && !submitBtn.disabled) {
                const loadingText = form.getAttribute('data-loading-text') || 'Processing...';
                submitBtn.disabled = true;
                submitBtn.innerHTML = `
                    <span class="spinner-border spinner-border-sm me-2" role="status" aria-hidden="true"></span>
                    <span>${loadingText}</span>
                `;
                form.submit();
            }
        });
    });

    // Helper: Escape HTML
    function escapeHtml(text) {
        const div = document.createElement('div');
        div.textContent = text;
        return div.innerHTML;
    }
});

/**
 * Global option selection helper for MCQ cards
 */
function selectMCQOption(letter, element) {
    const parentContainer = element.closest('.row') || element.parentElement;
    parentContainer.querySelectorAll('.option-card').forEach(card => {
        card.classList.remove('selected', 'active');
        const radio = card.querySelector('input[type="radio"]');
        if (radio) radio.checked = false;
    });

    element.classList.add('selected', 'active');
    const radio = element.querySelector('input[type="radio"]');
    if (radio) radio.checked = true;

    const hiddenInput = document.getElementById('selectedAnswerInput');
    if (hiddenInput) {
        hiddenInput.value = letter;
    }
}
